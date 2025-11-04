# Weather-Triggered Playlist App (Streamlit Edition)

## What this is
A Streamlit app that:
- Fetches current weather for a city using OpenWeather API
- Maps the weather to a mood
- Uses Spotify Client Credentials Flow to search for playlists matching that mood
- Displays clickable playlist cards in a fun UI

## Setup (local)

1. Install Python 3.9+
2. Unzip this project and open a terminal in the project folder
3. Create a virtual environment (recommended)
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # mac/linux
   source venv/bin/activate
   ```
4. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and fill the three keys:
   - `SPOTIFY_CLIENT_ID`
   - `SPOTIFY_CLIENT_SECRET`
   - `OPENWEATHER_API_KEY`
6. Run the app
   ```bash
   streamlit run app.py
   ```
7. The app opens at http://localhost:8501

## Notes
- This app uses Spotify's Client Credentials Flow so it only accesses public playlists.
- For deployment use Streamlit Cloud or package as a container. Keep secrets safe.
- If Spotify token requests fail, double-check your client id and secret.
