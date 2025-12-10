"""Email service for sending verification emails."""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from typing import Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails."""
    
    @staticmethod
    def _load_email_template(template_name: str) -> str:
        """
        Load HTML email template from file.
        
        Args:
            template_name: Name of the template file (e.g., 'verify_email.html')
            
        Returns:
            Template content as string
            
        Raises:
            FileNotFoundError: If template file doesn't exist
        """
        # Get the project root directory (parent of app directory)
        project_root = Path(__file__).parent.parent.parent
        template_path = project_root / "app" / "templates" / "emails" / template_name
        
        if not template_path.exists():
            raise FileNotFoundError(f"Email template not found: {template_path}")
        
        with open(template_path, "r", encoding="utf-8") as f:
            return f.read()
    
    @staticmethod
    def _replace_template_placeholders(template: str, **kwargs) -> str:
        """
        Replace placeholders in template with actual values.
        
        Args:
            template: Template string with placeholders like {AdminName}
            **kwargs: Key-value pairs for replacement
            
        Returns:
            Template with placeholders replaced
        """
        result = template
        for key, value in kwargs.items():
            placeholder = f"{{{key}}}"
            result = result.replace(placeholder, str(value))
        return result
    
    @staticmethod
    def send_verification_email(
        to_email: str,
        admin_name: str,
        verification_link: str
    ) -> bool:
        """
        Send email verification email to admin.
        
        Args:
            to_email: Recipient email address
            admin_name: Name of the admin
            verification_link: Full URL for email verification
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Load HTML template
            template = EmailService._load_email_template("verify_email.html")
            
            # Replace placeholders
            html_content = EmailService._replace_template_placeholders(
                template,
                AdminName=admin_name,
                VerificationLink=verification_link
            )
            
            # Create message
            msg = MIMEMultipart("alternative")
            msg["Subject"] = "Verify Your Email - WebNotify"
            msg["From"] = f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>" if settings.EMAIL_FROM else settings.EMAIL_FROM_NAME
            msg["To"] = to_email
            
            # Create plain text version (fallback)
            text_content = f"""
Hello {admin_name},

Please verify your email address by clicking the following link:

{verification_link}

If you did not create an account, please ignore this email.

Best regards,
WebNotify Team
"""
            
            # Attach both plain text and HTML versions
            part1 = MIMEText(text_content, "plain")
            part2 = MIMEText(html_content, "html")
            
            msg.attach(part1)
            msg.attach(part2)
            
            # Send email
            if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
                logger.warning("SMTP credentials not configured. Email not sent.")
                return False
            
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                if settings.SMTP_USE_TLS:
                    server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)
            
            logger.info(f"Verification email sent successfully to {to_email}")
            return True
            
        except FileNotFoundError as e:
            logger.error(f"Email template not found: {e}")
            return False
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error while sending email: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending verification email: {e}")
            return False

