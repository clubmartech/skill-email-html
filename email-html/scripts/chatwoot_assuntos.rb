# E-mails do Chatwoot em português (skill email-html).
# Monte em /app/config/initializers/zz_emails_pt.rb (rails e sidekiq), ao lado das views geradas por chatwoot.py.
# 1. E-mail sem conta (senha, confirmação, convite) usa o DEFAULT_LOCALE do .env (pt_BR) em vez do :en do Rails.
# 2. Os avisos da equipe têm o assunto fixo em inglês no código; aqui ele vira português, pelo nome da ação.
# Conferir a cada upgrade do Chatwoot (nomes das ações e de send_mail_with_liquid).

module EmailLocalePadrao
  private

  def switch_locale(&)
    padrao = ENV.fetch('DEFAULT_LOCALE', nil)
    return super if Current.account.present? || padrao.blank? || I18n.available_locales.map(&:to_s).exclude?(padrao)

    I18n.with_locale(padrao, &)
  end
end

module AssuntosTraduzidos
  def send_mail_with_liquid(*args)
    opcoes = args.first
    assunto = assunto_pt
    opcoes = opcoes.merge(subject: assunto) if assunto.present? && opcoes.is_a?(Hash)
    super(opcoes, *args.drop(1))
  end

  private

  def assunto_pt
    id = @conversation&.display_id
    contato = @conversation&.contact&.name.presence || 'um contato'
    caixa = @conversation&.inbox&.name
    case action_name
    when 'conversation_creation' then "Nova conversa ##{id}: #{contato} (#{caixa})"
    when 'conversation_assignment' then "Conversa ##{id} atribuída a você"
    when 'conversation_mention' then "#{@message&.sender&.try(:available_name) || 'Alguém'} mencionou você na conversa ##{id}"
    when 'assigned_conversation_new_message' then "Mensagem nova na sua conversa ##{id}"
    when 'participating_conversation_new_message' then "Mensagem nova na conversa ##{id}, que você acompanha"
    when 'sla_missed_first_response' then "Conversa ##{id} passou do prazo de primeira resposta"
    when 'sla_missed_next_response' then "Conversa ##{id} passou do prazo de próxima resposta"
    when 'sla_missed_resolution' then "Conversa ##{id} passou do prazo de resolução"
    when 'voice_call_missed' then "Ligação perdida de #{contato} (#{caixa})"
    end
  end
end

Rails.application.config.to_prepare do
  ApplicationMailer.prepend(EmailLocalePadrao) unless ApplicationMailer < EmailLocalePadrao
  mailer = AgentNotifications::ConversationNotificationsMailer
  mailer.prepend(AssuntosTraduzidos) unless mailer < AssuntosTraduzidos
end
