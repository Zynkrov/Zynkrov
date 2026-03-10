import time
import os
import logging
from supabase import create_client, Client

# ------------------------------------------------
# CONFIGURATION
# ------------------------------------------------

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY:
    raise Exception("❌ Variables d'environnement Supabase manquantes.")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)

# ------------------------------------------------
# LOGGING PROPRE
# ------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# ------------------------------------------------
# WORKER PRINCIPAL
# ------------------------------------------------

def run_worker():

    logging.info("🚀 Zynkrov Worker démarré - En attente de jobs")

    while True:

        try:

            # 1️⃣ Récupérer le prochain job sécurisé
            response = supabase.rpc("get_next_generation").execute()

            job = response.data[0] if response.data and len(response.data) > 0 else None

            if job:

                job_id = job["id"]
                logging.info(f"🎬 Job trouvé : {job_id}")

                try:

                    # ------------------------------------------------
                    # IA / GPU PROCESSING
                    # ------------------------------------------------

                    # Ici tu appelleras ton moteur FastAvatar / Wav2Lip / etc
                    # Exemple simulation

                    logging.info("🧠 Génération vidéo en cours...")

                    time.sleep(5)

                    video_result_url = f"https://storage.zynkrov.com/videos/{job_id}.mp4"

                    # ------------------------------------------------
                    # SUCCÈS
                    # ------------------------------------------------

                    supabase.rpc(
                        "complete_generation",
                        {
                            "p_job_id": job_id,
                            "p_video_url": video_result_url
                        }
                    ).execute()

                    logging.info(f"✅ Vidéo livrée : {job_id}")

                except Exception as generation_error:

                    logging.error(f"❌ Erreur IA : {generation_error}")

                    # ------------------------------------------------
                    # FAIL + REMBOURSEMENT AUTO
                    # ------------------------------------------------

                    supabase.rpc(
                        "fail_generation",
                        {
                            "p_job_id": job_id,
                            "p_error_message": str(generation_error)
                        }
                    ).execute()

            else:

                # Aucun job → attendre
                time.sleep(5)

        except Exception as connection_error:

            logging.error(f"⚠️ Erreur connexion DB : {connection_error}")

            # attendre avant retry
            time.sleep(10)


# ------------------------------------------------
# LANCEMENT
# ------------------------------------------------

if __name__ == "__main__":
    run_worker()
