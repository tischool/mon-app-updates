import requests
import json
import os
import sys
from packaging import version
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from kivymd.app import MDApp
import threading

class UpdateChecker:
    def __init__(self):
        self.current_version = self.get_current_version()
        self.update_url = "https://raw.githubusercontent.com/votrenom/tischool-updates/main/update.json"
        self.dialog = None

    def get_current_version(self):
        """Récupère la version actuelle de l'application"""
        try:
            version_path = os.path.join(os.path.dirname(__file__), '..', 'version.txt')
            with open(version_path, 'r') as f:
                return f.read().strip()
        except:
            return "1.0.0"

    def check_for_updates(self, show_message=False):
        """Vérifie les mises à jour disponibles"""
        try:
            # Pour l'exemple, on simule une réponse
            # En production, utilisez: response = requests.get(self.update_url)
            # data = response.json()
            
            # Simulation de données de mise à jour
            data = {
                "version": "1.0.1",
                "release_date": "2023-10-15",
                "download_url": "https://github.com/votrenom/tischool/releases/download/v1.0.1/TISchool_Installer.exe",
                "release_notes": "Correction de bugs\nNouvelle fonctionnalité ajoutée",
                "mandatory": False,
                "changelog": [
                    "Correction des problèmes de connexion",
                    "Amélioration de l'interface utilisateur",
                    "Nouveau système de sauvegarde"
                ]
            }
            
            latest_version = data['version']
            
            if version.parse(latest_version) > version.parse(self.current_version):
                self.show_update_dialog(data, show_message)
                return True
            else:
                if show_message:
                    self.show_dialog("Information", "Vous avez déjà la dernière version de l'application.")
                return False
                
        except Exception as e:
            print(f"Erreur lors de la vérification des mises à jour: {e}")
            if show_message:
                self.show_dialog("Erreur", f"Impossible de vérifier les mises à jour: {str(e)}")
            return False

    def show_update_dialog(self, update_info, show_message):
        """Affiche la dialog de mise à jour"""
        app = MDApp.get_running_app()
        
        changelog_text = "\n".join([f"• {item}" for item in update_info.get('changelog', [])])
        
        text_content = f"""
Nouvelle version {update_info['version']} disponible!

Notes de version:
{update_info['release_notes']}

Ce qui change:
{changelog_text}

Date de publication: {update_info['release_date']}
        """
        
        buttons = [
            MDFlatButton(
                text="Télécharger",
                theme_text_color="Custom",
                text_color=app.theme_cls.primary_color,
                on_release=lambda x: self.download_update(update_info['download_url'])
            ),
            MDFlatButton(
                text="Plus tard",
                theme_text_color="Custom",
                text_color=app.theme_cls.primary_color,
                on_release=lambda x: self.dialog.dismiss()
            )
        ]
        
        # Si la mise à jour est obligatoire, on ne permet pas de la refuser
        if update_info.get('mandatory', False):
            buttons = [
                MDFlatButton(
                    text="Télécharger maintenant",
                    theme_text_color="Custom",
                    text_color=app.theme_cls.primary_color,
                    on_release=lambda x: self.download_update(update_info['download_url'])
                )
            ]
        
        self.dialog = MDDialog(
            title=f"Mise à jour disponible - Version {update_info['version']}",
            text=text_content,
            buttons=buttons
        )
        self.dialog.open()

    def download_update(self, download_url):
        """Télécharge la mise à jour"""
        try:
            import webbrowser
            webbrowser.open(download_url)
            self.dialog.dismiss()
            self.show_dialog("Information", "Le téléchargement a commencé dans votre navigateur. Veuillez installer la nouvelle version une fois le téléchargement terminé.")
        except Exception as e:
            self.show_dialog("Erreur", f"Impossible d'ouvrir le lien de téléchargement: {str(e)}")

    def show_dialog(self, title, text):
        """Affiche une boîte de dialogue"""
        app = MDApp.get_running_app()
        if self.dialog:
            self.dialog.dismiss()
            
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=app.theme_cls.primary_color,
                    on_release=lambda x: self.dialog.dismiss()
                )
            ]
        )
        self.dialog.open()

    def check_in_background(self):
        """Vérifie les mises à jour en arrière-plan"""
        thread = threading.Thread(target=self.check_for_updates)
        thread.daemon = True
        thread.start()