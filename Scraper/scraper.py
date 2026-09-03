import requests
from bs4 import BeautifulSoup
import os
import time

# Define the target website
URL = "https://novelfire.net/book/the-yun-familys-ninth-child-is-an-imp"
MAX_CHAPTERS = 100  # Set the maximum number of chapters to scrape
skip_phrases = ["If you find any errors (non-standard content, ads redirect, broken links, etc..), Please let us know so we can fix it as soon as possible."]

fileName = URL[27:]

os.makedirs(f"books/{fileName}", exist_ok=True)

session = requests.Session()
response = session.get(URL, headers={'User-Agent': 'Mozilla/5.0'})


try:
  if os.path.exists(fileName):
    print(f"Error: '{fileName}' already exists. Use overwrite=True to replace it.")
  else:




    with open(fileName, "x", encoding='utf-8') as file:
      file.write("")

      session = requests.Session()
      response = session.get(URL, headers={'User-Agent': 'Mozilla/5.0'})

      if response.status_code == 200:
        current_chapter = 1
        scraped_content = BeautifulSoup(response.content, "html.parser")

        title = scraped_content.find(class_="novel-title text2row").text.strip()
        author = scraped_content.find(class_="author").find(class_="property-item").text.strip()
        cover = scraped_content.find("figure", class_="cover").find("img")["src"]
        chapters = int(scraped_content.find("div", class_="header-stats").find("span").find("strong").text.strip())
        summary = scraped_content.find("div", class_="summary").text.strip()

        os.makedirs(f"books/{title}")
        file.write(f"Title: {title} \n")
        file.write(f"Author: {author} \n")
        file.write(f"Cover: {cover} \n")
        file.write(f"Chapters: {chapters} \n")
        file.write(f"{summary} \n")

        for current_chapter in range(1, min(chapters, MAX_CHAPTERS) + 1):
          chapter_url = f"{URL}/chapter-{current_chapter}"
          response = session.get(chapter_url, headers={'User-Agent': 'Mozilla/5.0'})
  
          print(chapter_url)
          time.sleep(1)
        
          scraped_content = BeautifulSoup(response.content, "html.parser")
          chapter_title = scraped_content.find("span", class_="chapter-title").text.strip()
          file.write(f"\n\n\n\n\n{chapter_title} \n")
  
          chapter_content = scraped_content.find("div", id="chapter-container").find_all("p")
  
          for paragraph in chapter_content:
            if paragraph.text.strip() in skip_phrases:
              continue
            else:
              file.write(f"{paragraph.text.strip()}\n\n")
      else:
        print(f"Failed to retrieve data. Status code: {response.status_code}")
except FileExistsError:
  print(f"Error: '{filename}' already exists.")
except OSError as e:
  print(f"File operation failed: {e}")



# 1. Look at Book information on main page




# def create_text_file(filename, content, overwrite=False):
#     """
#     Creates a text file with the given filename and writes the provided content.
    
#     :param filename: Name of the file to create (e.g., 'myfile.txt')
#     :param content: String content to write into the file
#     :param overwrite: If False, prevents overwriting an existing file
#     """
#     try:
#         # Check if file exists and overwrite is disabled
#         if not overwrite and os.path.exists(filename):
#             print(f"Error: '{filename}' already exists. Use overwrite=True to replace it.")
#             return
        
#         # Open file in write mode ('w') or exclusive creation mode ('x')
#         mode = 'w' if overwrite else 'x'
#         with open(filename, mode, encoding='utf-8') as file:
#             file.write(content)
        
#         print(f"File '{filename}' created successfully.")
    
#     except FileExistsError:
#         print(f"Error: '{filename}' already exists.")
#     except OSError as e:
#         print(f"File operation failed: {e}")
    # 2. Parse the raw HTML content
    #soup = BeautifulSoup(response.content, "html.parser")
    
    # 3. Find the container housing all the job cards
    #paragraphs = soup.find(id="content")
    
    # 4. Extract individual job elements
    # paragraphs = results.find_all("p")

    #for paragraph in paragraphs:
    #    print(paragraph.text.strip())



    
    # print(f"Found {len(paragraphs)} paragraphs in chapter:\n")
    
    # # 5. Loop through each card and extract text details
    # for paragraph in paragraphs:
    #     paragraph_content = paragraph.find("p")
        
    #     paragraph = paragraph_content.text.strip()
        
    #     print(f"Text: {paragraph}")

