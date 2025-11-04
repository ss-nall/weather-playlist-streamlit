import streamlit as st
import requests
import random
import spotipy
from spotipy.oauth2 import SpotifyOAuth

# ---------------- CONFIG ----------------
SPOTIFY_CLIENT_ID = "bd97e351425d4598b163b049cd8ddd2f"
SPOTIFY_CLIENT_SECRET = "1a9133633f9b41269c7f5bc17ec50b83"
OPENWEATHER_API_KEY = "339c942ff7ec0d11f98437a75d38ce8a"
REDIRECT_URI = "http://127.0.0.1:8501"

st.set_page_config(page_title="WeatherTune Pro", page_icon="🎧", layout="wide")

# ---------------- STYLES ----------------
st.markdown("""
<style>
.stApp {
  background: linear-gradient(160deg, #0a192f 0%, #1e3a8a 50%, #6d28d9 100%);
  color: #f1f5f9;
  font-family: 'Poppins', sans-serif;
}
.title {
  text-align: center;
  font-size: 46px;
  font-weight: 800;
  margin-top: 10px;
  color: #a5b4fc;
  text-shadow: 0 0 12px rgba(168, 85, 247, 0.7);
}
.subtitle {
  text-align: center;
  font-size: 18px;
  opacity: 0.85;
  margin-bottom: 25px;
}
.card {
  background: rgba(255,255,255,0.07);
  padding: 16px;
  border-radius: 14px;
  text-align: center;
  transition: 0.3s;
  box-shadow: 0 4px 12px rgba(0,0,0,0.3);
}
.card:hover {
  background: rgba(255,255,255,0.12);
  transform: translateY(-3px);
}
</style>
""", unsafe_allow_html=True)

st.markdown("<div class='title'>WeatherTune Pro 🎧</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Weather-based music mood generator that changes with your sky ☁️🌦️</div>", unsafe_allow_html=True)

# ---------------- SPOTIFY AUTH ----------------
def get_spotify_client():
    try:
        return spotipy.Spotify(auth_manager=SpotifyOAuth(
            client_id=SPOTIFY_CLIENT_ID,
            client_secret=SPOTIFY_CLIENT_SECRET,
            redirect_uri=REDIRECT_URI,
            scope="user-read-private user-read-playback-state user-modify-playback-state"
        ))
    except Exception as e:
        st.error(f"Spotify Auth failed: {e}")
        return None

# ---------------- LOCATION ----------------
st.markdown("### 🌍 Auto Detect Location or Enter City")

get_location_js = """
<script>
navigator.geolocation.getCurrentPosition(
  (pos) => {
    const lat = pos.coords.latitude;
    const lon = pos.coords.longitude;
    const params = new URLSearchParams(window.location.search);
    params.set("lat", lat);
    params.set("lon", lon);
    window.location.search = params.toString();
  },
  (err) => console.log("Location access denied or unavailable")
);
</script>
"""
st.components.v1.html(get_location_js, height=0)

params = st.query_params
lat = params.get("lat", [None])[0]
lon = params.get("lon", [None])[0]

city = None
weather_data = None

if lat and lon:
    st.success("✅ Location detected successfully!")
    weather_url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={OPENWEATHER_API_KEY}&units=metric"
    weather_data = requests.get(weather_url).json()
    city = weather_data.get("name")
else:
    city = st.text_input("Enter city name:")
    if city:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
        weather_data = requests.get(url).json()

# ---------------- WEATHER ----------------
if weather_data and weather_data.get("cod") == 200:
    temp = weather_data["main"]["temp"]
    condition = weather_data["weather"][0]["main"]
    desc = weather_data["weather"][0]["description"].title()
    st.metric(label=f"🌡️ {city}", value=f"{temp} °C", delta=condition)
    st.caption(f"Description: {desc}")
else:
    st.info("Please allow location access or enter a valid city name.")

# ---------------- MOOD MAPPING ----------------
weather_to_mood = {
    "Clear": "summer pop hits",
    "Clouds": "chill indie vibes",
    "Rain": "lofi beats",
    "Thunderstorm": "energetic rock",
    "Drizzle": "soft acoustic",
    "Snow": "cozy winter jazz",
    "Mist": "ambient relax",
    "Fog": "deep focus",
    "Haze": "dream pop"
}

# ---------------- PLAYLISTS ----------------
if weather_data and weather_data.get("cod") == 200:
    mood = weather_to_mood.get(condition, "world music")
    spotify = get_spotify_client()

    if spotify:
        results = spotify.search(q=mood, type="playlist", limit=25)
        playlists = results.get("playlists", {}).get("items", [])
        random.shuffle(playlists)
        selected = playlists[:6]

        st.markdown(f"### 🎶 Curated Playlists for {city} — {mood.title()}")

        cols = st.columns(3)
        for i, playlist in enumerate(selected):
            if not playlist or not isinstance(playlist, dict):
                continue
            with cols[i % 3]:
                images = playlist.get("images") or []
                image = images[0]["url"] if images and images[0].get("url") else None
                if image:
                    st.image(image, use_container_width=True)
                name = playlist.get("name", "Untitled")
                link = playlist.get("external_urls", {}).get("spotify", "#")
                st.markdown(f"**[{name}]({link})**")
                st.caption(playlist.get("description") or "No description available.")
    else:
        st.error("Spotify connection failed. Please check your credentials.")

# ---------------- SIDEBAR ----------------
st.sidebar.title("🎵 Connect Spotify")
st.sidebar.markdown("To stream directly in your Spotify app, link your account below.")
st.sidebar.link_button("Login with Spotify", REDIRECT_URI)
