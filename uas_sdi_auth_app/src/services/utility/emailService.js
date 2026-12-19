class EmailService {
  sendAccountNotice({ recipientEmail, noticeType, payload }) {
    // Simulated SMTP dispatch for local/UAS demonstration
    const dispatchedAt = new Date().toISOString();
    console.log(`[EmailService] Sending ${noticeType} to ${recipientEmail}`, payload);
    return {
      sent: true,
      recipientEmail,
      noticeType,
      dispatchedAt
    };
  }
}

module.exports = new EmailService();
