import os
import streamlit as st
import firebase_admin
from firebase_admin import credentials, auth

def init_firebase():
    """Initializes the Firebase Admin SDK safely using your credentials JSON."""
    if not firebase_admin._apps:
        cred_path = "firebase_credentials.json"
        if os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
        else:
            st.error("❌ Firebase configuration error: 'firebase_credentials.json' not found.")

def verify_google_token(id_token):
    """Verifies the incoming token from Google and returns user account details."""
    try:
        init_firebase()
        decoded_token = auth.verify_id_token(id_token)
        return {
            "email": decoded_token.get("email"),
            "name": decoded_token.get("name", "Google User"),
            "success": True
        }
    except Exception as e:
        return {"success": False, "error": str(e)}