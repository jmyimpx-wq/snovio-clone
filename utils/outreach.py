import smtplib, ssl
from email.mime.text import MIMEText
from typing import List, Tuple, Optional

def send_bulk_smtp(host: str, port: int, username: str, password: str, from_addr: str,
                   recipients: List[str], subject: str, html_body: str, use_tls: bool=True) -> Tuple[int, int, Optional[str]]:
    sent, failed = 0, 0
    try:
        if use_tls:
            context = ssl.create_default_context()
            server = smtplib.SMTP(host, port, timeout=20)
            server.starttls(context=context)
        else:
            server = smtplib.SMTP_SSL(host, port, timeout=20)
        server.login(username, password)
        for to in recipients:
            try:
                msg = MIMEText(html_body, "html")
                msg["Subject"] = subject
                msg["From"] = from_addr
                msg["To"] = to
                server.sendmail(from_addr, [to], msg.as_string())
                sent += 1
            except Exception:
                failed += 1
        server.quit()
        return sent, failed, None
    except Exception as e:
        return sent, failed, str(e)
