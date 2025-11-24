from pytube import Search, YouTube

def get_top_videos(keyword):
    try:
        search_results = Search(keyword).results  # Get search results
    except Exception as e:
        print(f"Error fetching search results: {e}")
        return []

    videos = []
    
    for video in search_results[:5]:  # Get top 5 results
        try:
            # Extract video metadata directly
            title = video.title
            url = video.watch_url
            channel = video.author
            views = video.views if isinstance(video.views, int) else 0  # Ensure views is an int
            upload_date = video.publish_date.strftime("%Y-%m-%d") if video.publish_date else "N/A"

            videos.append({
                "title": title,
                "url": url,
                "channel": channel,
                "views": views,
                "upload_date": upload_date
            })

        except Exception as e:
            print(f"Error processing video {video.watch_url}: {e}")
            continue  # Skip this video and move to the next one

    return videos

# Example usage
if __name__ == "__main__":
    keyword = "AI Agent Building"
    top_videos = get_top_videos(keyword)
    
    for video in top_videos:
        print(f"Title: {video['title']}")
        print(f"URL: {video['url']}")
        print(f"Channel: {video['channel']}")
        print(f"Views: {video['views']}")
        print(f"Upload Date: {video['upload_date']}")
        print("-" * 50)
