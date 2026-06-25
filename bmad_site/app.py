from __future__ import annotations

import os
import secrets
from pathlib import Path
from urllib.parse import urlencode

import requests
from flask import Flask, redirect, render_template, request, session, url_for
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
from werkzeug.security import check_password_hash, generate_password_hash

from bmad_site.content import SITE_CONTENT


USER_STORE: dict[str, dict[str, str]] = {}
DEFAULT_BANK_CONNECTOR = "Tink"
RELIABILITY_SCORE_NAME = "RentPassport Score"
DIRECTORY_NAME = "RentPassport Directory"


def create_app() -> Flask:
    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")
    app = Flask(
        __name__,
        template_folder=str(project_root / "templates"),
        static_folder=str(project_root / "static"),
        static_url_path="/static",
    )
    app.config["SECRET_KEY"] = "rentflow-dev-secret"
    app.config["GOOGLE_CLIENT_ID"] = os.getenv("GOOGLE_CLIENT_ID", "")
    app.config["GOOGLE_CLIENT_SECRET"] = os.getenv("GOOGLE_CLIENT_SECRET", "")
    app.config["TINK_CLIENT_ID"] = os.getenv("TINK_CLIENT_ID", "")
    app.config["TINK_CLIENT_SECRET"] = os.getenv("TINK_CLIENT_SECRET", "")
    app.config["TINK_MARKET"] = os.getenv("TINK_MARKET", "BE")

    oauth = OAuth(app)
    google = oauth.register(
        name="google",
        client_id=app.config["GOOGLE_CLIENT_ID"],
        client_secret=app.config["GOOGLE_CLIENT_SECRET"],
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )

    def google_is_configured() -> bool:
        return bool(app.config["GOOGLE_CLIENT_ID"] and app.config["GOOGLE_CLIENT_SECRET"])

    def tink_is_configured() -> bool:
        return bool(app.config["TINK_CLIENT_ID"] and app.config["TINK_CLIENT_SECRET"])

    @app.get("/")
    def home() -> str:
        return render_template("index.html", content=SITE_CONTENT)

    @app.route("/tenant/auth", methods=["GET", "POST"])
    def tenant_auth() -> str:
        mode = request.values.get("mode", "signup")
        error = request.args.get("oauth_error", "")

        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            full_name = request.form.get("full_name", "").strip()

            if not email or not password:
                error = "Email and password are required."
            elif mode == "signup":
                if not full_name:
                    error = "Please provide your full name."
                elif email in USER_STORE:
                    error = "This email is already registered. Please log in."
                else:
                    USER_STORE[email] = {
                        "name": full_name,
                        "email": email,
                        "password_hash": generate_password_hash(password),
                        "auth": "email",
                    }
                    session["tenant_user"] = {
                        "name": full_name,
                        "email": email,
                        "auth": "email",
                    }
                    return redirect(url_for("onboarding"))
            else:
                user = USER_STORE.get(email)
                if not user or not check_password_hash(user["password_hash"], password):
                    error = "Invalid email or password."
                else:
                    session["tenant_user"] = {
                        "name": user["name"],
                        "email": user["email"],
                        "auth": "email",
                    }
                    return redirect(url_for("onboarding"))

        return render_template("tenant_auth.html", mode=mode, error=error, content=SITE_CONTENT)

    @app.get("/auth/google")
    def auth_google() -> str:
        if not google_is_configured():
            return redirect(
                url_for(
                    "tenant_auth",
                    mode="signup",
                    oauth_error="Google login is not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET.",
                )
            )

        redirect_uri = url_for("auth_google_callback", _external=True)
        return google.authorize_redirect(redirect_uri)

    @app.get("/auth/google/callback")
    def auth_google_callback() -> str:
        if not google_is_configured():
            return redirect(
                url_for(
                    "tenant_auth",
                    mode="signup",
                    oauth_error="Google login is not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET.",
                )
            )

        try:
            token = google.authorize_access_token()
        except Exception:
            return redirect(
                url_for(
                    "tenant_auth",
                    mode="login",
                    oauth_error="Google authentication failed. Please try again.",
                )
            )

        user_info = token.get("userinfo")
        if not user_info:
            user_info = google.parse_id_token(token)

        if not user_info:
            return redirect(
                url_for(
                    "tenant_auth",
                    mode="login",
                    oauth_error="Unable to fetch your Google profile.",
                )
            )

        email = (user_info.get("email") or "").strip().lower()
        if not email:
            return redirect(
                url_for(
                    "tenant_auth",
                    mode="login",
                    oauth_error="Google did not return an email address.",
                )
            )

        full_name = (user_info.get("name") or "").strip() or email.split("@")[0]
        USER_STORE[email] = {
            "name": full_name,
            "email": email,
            "password_hash": USER_STORE.get(email, {}).get("password_hash", ""),
            "auth": "google",
        }
        session["tenant_user"] = {
            "name": full_name,
            "email": email,
            "auth": "google",
        }
        return redirect(url_for("onboarding"))

    @app.route("/onboarding", methods=["GET", "POST"])
    def onboarding() -> str:
        tenant_user = session.get("tenant_user")
        if not tenant_user:
            return redirect(url_for("tenant_auth", mode="signup"))

        if request.method == "POST":
            selected_profile = request.form.get("selected_profile", "").strip().lower()
            route_map = {
                "tenant": "tenant",
                "landlord": "landlord",
                "agency": "agency",
            }
            destination = route_map.get(selected_profile)
            if destination:
                tenant_user["profile"] = selected_profile
                session["tenant_user"] = tenant_user
                return redirect(url_for(destination))

        return render_template("onboarding.html", content=SITE_CONTENT)

    @app.get("/tenant")
    def tenant() -> str:
        tenant_user = session.get("tenant_user")
        if not tenant_user:
            return redirect(url_for("tenant_auth", mode="signup"))

        return render_template(
            "tenant_overview.html",
            overview={
                "score_name": RELIABILITY_SCORE_NAME,
                "directory_name": DIRECTORY_NAME,
                "bank_connector": DEFAULT_BANK_CONNECTOR,
            },
            content=SITE_CONTENT,
        )

    @app.get("/tenant/dashboard")
    def tenant_dashboard() -> str:
        tenant_user = session.get("tenant_user")
        if not tenant_user:
            return redirect(url_for("tenant_auth", mode="signup"))

        tink_status = session.get("tink_status", {})
        tink_connected = bool(tink_status.get("connected"))

        return render_template(
            "tenant_dashboard.html",
            dashboard={
                "name": tenant_user["name"],
                "score_name": RELIABILITY_SCORE_NAME,
                "directory_name": DIRECTORY_NAME,
                "bank_connector": DEFAULT_BANK_CONNECTOR,
                "steps_total": 3,
                "current_step": 1,
                "tink_connected": tink_connected,
                "tink_accounts_count": tink_status.get("accounts_count", 0),
                "tink_message": tink_status.get("message", ""),
                "tink_ready": tink_is_configured(),
                "listing": {
                    "title": "Family house with garden and terrace - Nivelles",
                    "price": "EUR 1,200/month",
                    "meta": "Nivelles - 3 bedrooms",
                },
            },
            content=SITE_CONTENT,
        )

    @app.get("/tenant/connect-bank")
    def tenant_connect_bank() -> str:
        tenant_user = session.get("tenant_user")
        if not tenant_user:
            return redirect(url_for("tenant_auth", mode="signup"))

        if not tink_is_configured():
            session["tink_status"] = {
                "connected": False,
                "message": "Tink is not configured yet. Set TINK_CLIENT_ID and TINK_CLIENT_SECRET.",
            }
            return redirect(url_for("tenant_dashboard"))

        state = secrets.token_urlsafe(24)
        session["tink_oauth_state"] = state

        redirect_uri = url_for("tenant_connect_bank_callback", _external=True)
        auth_url = "https://link.tink.com/1.0/authorize/?" + urlencode(
            {
                "client_id": app.config["TINK_CLIENT_ID"],
                "redirect_uri": redirect_uri,
                "response_type": "code",
                "scope": "accounts:read transactions:read",
                "market": app.config["TINK_MARKET"],
                "locale": "en_GB",
                "state": state,
            }
        )
        return redirect(auth_url)

    @app.get("/tenant/connect-bank/callback")
    def tenant_connect_bank_callback() -> str:
        tenant_user = session.get("tenant_user")
        if not tenant_user:
            return redirect(url_for("tenant_auth", mode="signup"))

        if not tink_is_configured():
            session["tink_status"] = {
                "connected": False,
                "message": "Tink is not configured yet. Set TINK_CLIENT_ID and TINK_CLIENT_SECRET.",
            }
            return redirect(url_for("tenant_dashboard"))

        expected_state = session.pop("tink_oauth_state", "")
        received_state = request.args.get("state", "")
        if not expected_state or expected_state != received_state:
            session["tink_status"] = {
                "connected": False,
                "message": "Bank connection failed due to an invalid state. Please retry.",
            }
            return redirect(url_for("tenant_dashboard"))

        auth_code = request.args.get("code", "")
        if not auth_code:
            session["tink_status"] = {
                "connected": False,
                "message": "Bank connection was not completed.",
            }
            return redirect(url_for("tenant_dashboard"))

        token_url = "https://api.tink.com/api/v1/oauth/token"
        redirect_uri = url_for("tenant_connect_bank_callback", _external=True)
        try:
            token_response = requests.post(
                token_url,
                data={
                    "grant_type": "authorization_code",
                    "code": auth_code,
                    "redirect_uri": redirect_uri,
                },
                auth=(app.config["TINK_CLIENT_ID"], app.config["TINK_CLIENT_SECRET"]),
                timeout=15,
            )
            token_response.raise_for_status()
            access_token = token_response.json().get("access_token", "")
            if not access_token:
                raise ValueError("No access token returned by Tink")

            accounts_response = requests.get(
                "https://api.tink.com/data/v2/accounts",
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=15,
            )
            accounts_response.raise_for_status()
            accounts_data = accounts_response.json().get("accounts", [])

            session["tink_status"] = {
                "connected": True,
                "accounts_count": len(accounts_data),
                "message": f"Bank connected successfully via Tink ({len(accounts_data)} accounts).",
            }
        except Exception:
            session["tink_status"] = {
                "connected": False,
                "message": "Could not finalize bank connection with Tink. Please retry.",
            }

        return redirect(url_for("tenant_dashboard"))

    @app.get("/agency")
    def agency() -> str:
        tenant_user = session.get("tenant_user")
        if not tenant_user:
            return redirect(url_for("tenant_auth", mode="signup"))

        return render_template(
            "profile.html",
            page={
                "title": "Agency area",
                "lead": "Manage applicants and property demand as a professional agency.",
                "steps": [
                    "Collect complete applicant files",
                    "Coordinate owner and tenant expectations",
                    "Move qualified applicants faster",
                ],
            },
            content=SITE_CONTENT,
        )

    @app.get("/logout")
    def logout() -> str:
        session.pop("tenant_user", None)
        return redirect(url_for("home"))

    @app.get("/landlord")
    def landlord() -> str:
        return render_template(
            "profile.html",
            page={
                "title": "Landlord area",
                "lead": "Review reliable applications without endless sorting.",
                "steps": [
                    "Receive complete verified files",
                    "Compare applicants side by side",
                    "Decide with clearer risk signals",
                ],
            },
            content=SITE_CONTENT,
        )

    @app.get("/pricing")
    def pricing() -> str:
        plans = [
            {
                "name": "Starter",
                "price": "Free",
                "items": ["1 profile", "Basic verification", "Email support"],
            },
            {
                "name": "Pro",
                "price": "EUR 19/mo",
                "items": ["Unlimited shares", "Priority review", "Priority support"],
            },
        ]
        return render_template("simple_page.html", title="Pricing", items=plans, content=SITE_CONTENT)

    @app.get("/faq", endpoint="faq")
    @app.get("/about", endpoint="about")
    @app.get("/how-it-works", endpoint="how_it_works")
    @app.get("/demo", endpoint="demo")
    @app.get("/legal", endpoint="legal")
    def simple_pages() -> str:
        return render_template("simple_page.html", title="Coming soon", items=[], content=SITE_CONTENT)

    return app
