import concurrent.futures
import json
import os
import subprocess
import sys
import requests
from bs4 import BeautifulSoup

CLIP_DURATION = 5.5

OC = "https://officialcharts.com"
AR = "https://aria.com.au"
BB = "https://billboard.com"

CHART_REGISTRY = {
    "sheafm_big_top_100": {"name": "SHEAFM'S BIG TOP 100 SINGLES CHART", "source": "youtube_playlist", "url": os.environ.get("SHEAFM_PLAYLIST_URL", ""), "limit": 100},
    "uk_singles_top100": {"name": "OFFICIAL SINGLES CHART TOP 100", "source": "official", "url": OC + "/charts/singles-chart/", "limit": 100},
    "uk_singles_sales": {"name": "OFFICIAL SINGLES SALES CHART", "source": "official", "url": OC + "/charts/singles-sales-chart/", "limit": 100},
    "uk_singles_downloads": {"name": "OFFICIAL SINGLES DOWNLOADS CHART", "source": "official", "url": OC + "/charts/singles-downloads-chart/", "limit": 100},
    "uk_indie_singles": {"name": "OFFICIAL INDEPENDENT SINGLES CHART", "source": "official", "url": OC + "/charts/independent-singles-chart/", "limit": 50},
    "uk_indie_breakers": {"name": "OFFICIAL INDEPENDENT SINGLES BREAKERS CHART", "source": "official", "url": OC + "/charts/independent-singles-breakers-chart/", "limit": 20},
    "uk_trending": {"name": "UK OFFICIAL TRENDING CHART", "source": "official", "url": OC + "/charts/official-trending-chart/", "limit": 20},
    "uk_dance_singles": {"name": "UK OFFICIAL DANCE SINGLES", "source": "official", "url": OC + "/charts/dance-singles-chart/", "limit": 40},
    "uk_hiphop_rnb": {"name": "UK OFFICIAL HIP HOP & R&B SINGLES", "source": "official", "url": OC + "/charts/hip-hop-and-r-and-b-singles-chart/", "limit": 40},
    "uk_rock_metal": {"name": "UK OFFICIAL ROCK & METAL SINGLES", "source": "official", "url": OC + "/charts/rock-and-metal-singles-chart/", "limit": 40},
    "uk_afrobeats": {"name": "UK OFFICIAL AFROBEATS CHART", "source": "official", "url": OC + "/charts/afrobeats-chart/", "limit": 20},
    "uk_irish_singles": {"name": "OFFICIAL IRISH SINGLES CHART", "source": "official", "url": OC + "/charts/irish-singles-chart/", "limit": 50},
    "aria_top50_singles": {"name": "ARIA TOP 50 SINGLES CHART", "source": "aria", "url": AR + "/charts/singles-chart", "limit": 50},
    "aria_australian_singles": {"name": "ARIA TOP 20 AUSTRALIAN SINGLES", "source": "aria", "url": AR + "/charts/australian-artist-singles-chart", "limit": 20},
    "aria_dance_singles": {"name": "ARIA TOP 20 DANCE SINGLES", "source": "aria", "url": AR + "/charts/dance-singles-chart", "limit": 20},
    "aria_hiphop_rnb": {"name": "ARIA TOP 40 HIP HOP/R&B SINGLES", "source": "aria", "url": AR + "/charts/hip-hop-r-and-b-singles-chart", "limit": 40},
    "aria_country_singles": {"name": "ARIA TOP 40 COUNTRY SINGLES", "source": "aria", "url": AR + "/charts/country-singles-chart", "limit": 40},
    "aria_club_tracks": {"name": "ARIA TOP 50 CLUB TRACKS", "source": "aria", "url": AR + "/charts/club-tracks-chart", "limit": 50},
    "aria_new_music": {"name": "ARIA TOP 20 NEW MUSIC SINGLES", "source": "aria", "url": AR + "/charts/new-music-singles-chart", "limit": 20},
    "bb_hot_100": {"name": "BILLBOARD HOT 100", "source": "billboard", "url": BB + "/charts/hot-100/", "limit": 100},
    "bb_global_200": {"name": "BILLBOARD GLOBAL 200", "source": "billboard", "url": BB + "/charts/billboard-global-200/", "limit": 200},
    "bb_global_excl_us": {"name": "BILLBOARD GLOBAL EXCL. U.S.", "source": "billboard", "url": BB + "/charts/billboard-global-excl-us/", "limit": 200},
    "bb_pop_airplay": {"name": "BILLBOARD POP AIRPLAY", "source": "billboard", "url": BB + "/charts/pop-songs/", "limit": 40},
    "bb_streaming_songs": {"name": "BILLBOARD STREAMING SONGS", "source": "billboard", "url": BB + "/charts/streaming-songs/", "limit": 50},
    "bb_digital_song_sales": {"name": "BILLBOARD DIGITAL SONG SALES", "source": "billboard", "url": BB + "/charts/digital-song-sales/", "limit": 50},
    "bb_hot_rnb_hiphop": {"name": "BILLBOARD HOT R&B/HIP-HOP SONGS", "source": "billboard", "url": BB + "/charts/r-b-hip-hop-songs/", "limit": 50},
    "bb_hot_rap_songs": {"name": "BILLBOARD HOT RAP SONGS", "source": "billboard", "url": BB + "/charts/rap-song/", "limit": 25},
    "bb_hot_country_songs": {"name": "BILLBOARD HOT COUNTRY SONGS", "source": "billboard", "url": BB + "/charts/country-songs/", "limit": 50},
    "bb_hot_rock_alt": {"name": "BILLBOARD HOT ROCK & ALTERNATIVE SONGS", "source": "billboard", "url": BB + "/charts/rock-songs/", "limit": 50},
    "bb_hot_dance_electronic": {"name": "BILLBOARD HOT DANCE/ELECTRONIC SONGS", "source": "billboard", "url": BB + "/charts/dance-electronic-songs/", "limit": 50},
    "bb_hot_latin_songs": {"name": "BILLBOARD HOT LATIN SONGS", "source": "billboard", "url": BB + "/charts/latin-songs/", "limit": 50},
    "bb_afrobeats_songs": {"name": "BILLBOARD U.S. AFROBEATS SONGS", "source": "billboard", "url": BB + "/charts/billboard-u-s-afrobeats-songs/", "limit": 50},
    "bb_kpop_100": {"name": "BILLBOARD SOUTH KOREA SONGS", "source": "billboard", "url": BB + "/charts/south-korea-songs-hotw/", "limit": 25},
    "bb_uk_songs": {"name": "BILLBOARD U.K. SONGS", "source": "billboard", "url": BB + "/charts/official-uk-songs/", "limit": 25},
    "bb_canadian_hot_100": {"name": "BILLBOARD CANADIAN HOT 100", "source": "billboard", "url": BB + "/charts/canadian-hot-100/", "limit": 100},
}

def get_apple_metadata(title, artist):
    try:
        api = "https://apple.com" + "/search"
        resp = requests.get(api, params={"term": f"{artist} {title}", "entity": "song", "limit": 1, "country": "GB"}, timeout=10).json()
        track = next(iter(resp.get("results", list())), None)
        if not track:
            return {"cover": "", "album": title}
        return {"cover": track.get("artworkUrl100", "").replace("100x100bb", "1000x1000bb"), "album": track.get("collectionName", title)}
    except Exception:
        return {"cover": "", "album": title}

def parse_yt(raw, up):
    clean = next(iter(raw.split("("))).split("[")
    clean_str = next(iter(clean)).strip()
    if " - " in clean_str:
        a, t = clean_str.split(" - ", 1)
        return t.strip(), a.strip()
    return clean_str, up.replace(" - Topic", "").strip()

def scrape_songs(cfg):
        if src == "youtube_playlist":
        data = json.loads(subprocess.check_output(["yt-dlp", "--flat-playlist", "--dump-single-json", "--quiet", cfg["url"]], text=True))
        for idx, e in enumerate(data.get("entries", list())[:lim], 1):
            t, a = parse_yt(e.get("title", ""), e.get("uploader", ""))
            vid_url = "https://youtube.com" + "/watch?v=" + e["id"]
            songs.append({"rank": idx, "title": t, "artist": a, "last_week": "", "peak": "", "weeks": "", "duration": CLIP_DURATION, "direct_video_url": vid_url})
        return list(reversed(songs))
    

    if src == "youtube_playlist":
        data = json.loads(subprocess.check_output(["yt-dlp", "--flat-playlist", "--dump-single-json", "--quiet", cfg["url"]], text=True))
        for idx, e in enumerate(data.get("entries", list())[:lim], 1):
            t, a = parse_yt(e.get("title", ""), e.get("uploader", ""))
            vid_url = "https://youtube.com" + "/watch?v=" + e["id"]
            songs.append({"rank": idx, "title": t, "artist": a, "last_week": "-", "peak": str(idx), "weeks": "1", "duration": CLIP_DURATION, "direct_video_url": vid_url})
        return list(reversed(songs))

    soup = BeautifulSoup(requests.get(cfg["url"], headers={"User-Agent": "Mozilla/5.0"}).text, "html.parser")

        if src == "official":
        for idx, item in enumerate(soup.select(".chart-item-content")[:lim], 1):
            t = item.select_one(".chart-name span:last-child")
            a = item.select_one(".chart-artist span")
            lw_el = item.select_one(".movement span, .last-week span")
            pk_el = item.select_one(".peak span")
            wk_el = item.select_one(".weeks span")
            lw = lw_el.text.strip() if lw_el else "-"
            pk = pk_el.text.strip() if pk_el else str(idx)
            wk = wk_el.text.strip() if wk_el else "1"
            if t and a:
                songs.append({"rank": idx, "title": t.text.strip(), "artist": a.text.strip(), "last_week": lw, "peak": pk, "weeks": wk, "duration": CLIP_DURATION})

    elif src == "billboard":
        for idx, item in enumerate(soup.select("ul.o-chart-results-list-row")[:lim], 1):
            t = item.select_one("h3#title-of-a-story")
            a = t.find_next("span") if t else None
            labels = [s.text.strip() for s in item.select("li.o-chart-results-list__item span.c-label") if s.text.strip() not in ("NEW", "RE-ENTRY", "RE-\nENTRY")]
            _, lw, pk, wk = (labels + ["-", "-", str(idx), "1"])[:4]
            if t and a:
                songs.append({"rank": idx, "title": t.text.strip(), "artist": a.text.strip(), "last_week": lw, "peak": pk, "weeks": wk, "duration": CLIP_DURATION})
                

    elif src == "aria":
        for idx, item in enumerate(soup.select(".c-chart-item")[:lim], 1):
            t = item.select_one(".c-chart-item__title")
            a = item.select_one(".c-chart-item__artist")
            if t and a:
                songs.append({"rank": idx, "title": t.text.strip(), "artist": a.text.strip(), "last_week": "-", "peak": str(idx), "weeks": "1", "duration": CLIP_DURATION})

    return list(reversed(songs))

def download_clip(song):
    rank = song["rank"]
    meta = get_apple_metadata(song["title"], song["artist"])
    song["cover"] = meta["cover"]
    song["album"] = meta["album"]
    os.makedirs("public/clips", exist_ok=True)
    out = f"public/clips/rank_{rank}.mp4"
    target = song.get("direct_video_url") or f"ytsearch1:{song['artist']} - {song['title']}"

    yt_args = list()
    if os.path.exists("cookies.txt"):
        yt_args.extend(["--cookies", "cookies.txt"])

    res = subprocess.run(["yt-dlp", "--dump-json", "--no-playlist", "--quiet"] + yt_args + [target], capture_output=True, text=True)
    if res.returncode == 0 and res.stdout:
        first_line = next(iter(res.stdout.splitlines()))
        info = json.loads(first_line)
        hm = info.get("heatmap") or list()
        start = max(10.0, float(max(hm, key=lambda x: x.get("value", 0))["start_time"])) if hm else 45.0
        subprocess.run(["yt-dlp", "-f", "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]", "--download-sections", f"*{start}-{start + CLIP_DURATION}", "--force-keyframes-at-cuts", "--quiet"] + yt_args + ["-o", out, info["webpage_url"]], check=False)

    song["clip"] = f"clips/rank_{rank}.mp4" if os.path.exists(out) else None
    return song
    
    

def run_pipeline():
    arg = sys.argv.pop(1) if len(sys.argv) > 1 else "uk_singles_top100"
    cfg = CHART_REGISTRY[arg]
    chart = scrape_songs(cfg)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        chart = list(ex.map(download_clip, chart))
    chart.sort(key=lambda x: x["rank"], reverse=True)
    for i, s in enumerate(chart):
        s["chart_name"] = cfg["name"]
        s["progress"] = f"{i + 1} / {len(chart)}"
        nxt = chart.pop(i + 1) if i + 1 < len(chart) else None
        if nxt:
            chart.insert(i + 1, nxt)
        s["next_rank"] = f"#{nxt['rank']}" if nxt else "END"
    os.makedirs("src", exist_ok=True)
    with open("src/chart_data.json", "w") as f:
        json.dump(chart, f, indent=2)

run_pipeline()

