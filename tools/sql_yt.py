import yt_dlp
import mysql.connector

# Format duration into human-readable format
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

# Fetch YouTube videos
def get_top_videos(keyword):
    search_url = f"ytsearch5:{keyword}"  # Fetch top 25 search results
    ydl_opts = {
        'quiet': True,
        'extract_flat': False,  # Get full metadata
        'skip_download': True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_url, download=False)

    videos = []
    if 'entries' in info:
        for idx, entry in enumerate(info['entries'], start=1):
            if entry:  # Ensure entry is not None
                videos.append({
                    "id": idx,  # Assigning ID manually
                    "keyword": keyword,
                    "title": entry.get('title', 'N/A'),
                    "url": entry.get('webpage_url', 'N/A'),
                    "channel": entry.get('uploader', 'N/A'),
                    "upload_date": entry.get('upload_date', 'N/A'),  # YYYYMMDD format
                    "duration": format_duration(entry.get('duration')),
                    "description": entry.get('description', 'N/A'),
                    "type": entry.get('_type', 'video')
                })

    return videos

# Connect to MySQL Database
def connect_db():
    try:
        connection = mysql.connector.connect(
            host="localhost",       # Change if your MySQL host is different
            user="root",            # Change to your MySQL username
            password="Akkarao$08bujji",# Change to your MySQL password
            database="yt_videos" # Ensure this database exists
        )
        return connection
    except mysql.connector.Error as err:
        print(f"Error connecting to MySQL: {err}")
        return None

# Insert Data into MySQL Table
def insert_into_db(videos):
    connection = connect_db()
    if not connection:
        return

    try:
        cursor = connection.cursor()

        # Create the table if it does not exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS videos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                keyword VARCHAR(255),
                title TEXT NOT NULL,
                url TEXT NOT NULL,
                channel VARCHAR(255),
                upload_date DATE,
                duration VARCHAR(50),
                description TEXT,
                type VARCHAR(50)
            )
        """)

        # Insert data into the table
        sql = """
            INSERT INTO videos (keyword, title, url, channel, upload_date, duration, description, type)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        for video in videos:
            # Format the upload_date from YYYYMMDD to YYYY-MM-DD
            upload_date = video["upload_date"]
            formatted_date = (
                f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:]}" 
                if upload_date != "N/A" and len(upload_date) == 8 
                else None
            )

            values = (
                video["keyword"],
                video["title"],
                video["url"],
                video["channel"],
                formatted_date,
                video["duration"],
                video["description"],
                video["type"]
            )
            cursor.execute(sql, values)

        connection.commit()  # Save changes
        print("✅ Data inserted successfully!")

    except mysql.connector.Error as err:
        print(f"Error inserting data: {err}")
    finally:
        cursor.close()
        connection.close()

# Main Function
if __name__ == "__main__":
    keyword = "react javascript"
    top_videos = get_top_videos(keyword)
    
    # Insert into MySQL
    insert_into_db(top_videos)
    
    # Print the fetched data
    for video in top_videos:
        print(f"ID: {video['id']}")
        print(f"Keyword: {video['keyword']}")
        print(f"Title: {video['title']}")
        print(f"URL: {video['url']}")
        print(f"Channel: {video['channel']}")
        print(f"Upload Date: {video['upload_date']}")
        print(f"Duration: {video['duration']}")
        print(f"Description: {video['description']}")
        print(f"Type: {video['type']}")
        print("-" * 50)
