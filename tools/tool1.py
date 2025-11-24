import yt_dlp

def format_duration(seconds):
    if seconds is None:
        return "N/A"
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    duration = []
    if hours:
        duration.append(f"{hours} hours")
    if minutes:
        duration.append(f"{minutes} mins")
    if seconds or not duration:
        duration.append(f"{seconds} secs")
    return " ".join(duration)

def get_top_videos(keyword):
    search_url = f"ytsearch25:{keyword}"  # Fetch top 25 search results
    ydl_opts = {
        'quiet': True,
        'extract_flat': False,  # Get full metadata
        'skip_download': True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_url, download=False)

    videos = []
    video_id = 1  # Start ID from 1
    if 'entries' in info:
        for entry in info['entries']:
            if entry:  # Ensure entry is not None
                video = {
                    "id": video_id,  # Assigning ID manually
                    "keyword": keyword,  # Add keyword column
                    "title": entry.get('title', 'N/A'),
                    "url": entry.get('webpage_url', 'N/A'),
                    "channel": entry.get('uploader', 'N/A'),
                    "upload_date": entry.get('upload_date', 'N/A'),  # YYYYMMDD format
                    "duration": format_duration(entry.get('duration')),  # Convert duration
                    "description": entry.get('description', 'N/A'),  # Fetch description
                    "type": entry.get('_type', 'video')  # Fetch type from metadata
                }

                # Ensure at least title and URL exist before adding
                if video["title"] != "N/A" and video["url"] != "N/A":
                    videos.append(video)
                    video_id += 1  # Increment ID

    return videos

# Example usage
if __name__ == "__main__":
    keyword = "react javascript"
    top_videos = get_top_videos(keyword)

    for video in top_videos:
        upload_date = video["upload_date"]
        formatted_date = (
            f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:]}" 
            if upload_date != "N/A" and len(upload_date) == 8 
            else "N/A"
        )

        print(f"ID: {video['id']}")
        print(f"Keyword: {video['keyword']}")  # Print the keyword
        print(f"Title: {video['title']}")
        print(f"URL: {video['url']}")
        print(f"Channel: {video['channel']}")
        print(f"Upload Date: {formatted_date}")
        print(f"Duration: {video['duration']}")
        print(f"Description: {video['description']}")
        print(f"Type: {video['type']}")
        print("-" * 50)
