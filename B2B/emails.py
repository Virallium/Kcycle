import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives

log = logging.getLogger(__name__)


def envoyer_confirmation_partenaire(partenaire):
    """Prévient le partenaire que sa demande est acceptée."""
    destinataires = {partenaire.user.email, partenaire.email} - {''}
    if not destinataires:
        return

    prenom = partenaire.user.first_name or partenaire.nom_structure
    sujet = 'Votre demande de partenariat K-Cycle est confirmée'
    texte = (
        f"Bonjour {prenom},\n\n"
        f"Bonne nouvelle : la demande de partenariat de « {partenaire.nom_structure} » "
        "a été examinée et acceptée par l'équipe K-Cycle.\n\n"
        "Pour accéder à votre espace partenaire :\n"
        "1. Ouvrez l'application K-Cycle.\n"
        "2. Si vous êtes connecté(e), déconnectez-vous depuis le profil.\n"
        "3. Sur l'écran de connexion, touchez « Partenaire ? » et connectez-vous.\n\n"
        "Vous pourrez alors consulter les programmes, enregistrer vos sponsorisations "
        "et proposer des articles.\n\n"
        "Merci de votre confiance,\nL'équipe K-Cycle"
    )
    html = (
        f"<p>Bonjour {prenom},</p>"
        f"<p>Bonne nouvelle : la demande de partenariat de <b>{partenaire.nom_structure}</b> "
        "a été examinée et <b>acceptée</b> par l'équipe K-Cycle.</p>"
        "<p>Pour accéder à votre espace partenaire :</p>"
        "<ol><li>Ouvrez l'application K-Cycle.</li>"
        "<li>Si vous êtes connecté(e), déconnectez-vous depuis le profil.</li>"
        "<li>Sur l'écran de connexion, touchez <b>« Partenaire ? »</b> et connectez-vous.</li></ol>"
        "<p>Vous pourrez alors consulter les programmes, enregistrer vos sponsorisations "
        "et proposer des articles.</p>"
        "<p>Merci de votre confiance,<br>L'équipe K-Cycle</p>"
    )

    try:
        msg = EmailMultiAlternatives(sujet, texte, settings.DEFAULT_FROM_EMAIL,
                                     sorted(destinataires))
        msg.attach_alternative(html, 'text/html')
        msg.send()
    except Exception:
        # Un problème d'e-mail ne doit jamais empêcher la validation.
        log.exception("Échec de l'envoi de la confirmation au partenaire %s", partenaire.pk)