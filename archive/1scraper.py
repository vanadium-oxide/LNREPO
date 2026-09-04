"""Export sequential novel chapters from Novelfire to a Word document."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document
from selenium import webdriver
from selenium.common.exceptions import (
	NoSuchElementException,
	StaleElementReferenceException,
	TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


DEFAULT_URL = (
	"https://novelfire.net/book/the-yun-familys-ninth-child-is-an-imp/chapter-1"
)
CHAPTER_CONTAINER = (By.CSS_SELECTOR, "div.chapter-container")
NEXT_SELECTORS = (
	"a[rel='next']",
	"a.next",
	"a[aria-label*='next' i]",
	"button[aria-label*='next' i]",
)


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(
		description="Copy sequential Novelfire chapters into a Word document."
	)
	parser.add_argument("--start-url", default=DEFAULT_URL)
	parser.add_argument("--output", type=Path, default=Path("novel.docx"))
	parser.add_argument(
		"--max-chapters",
		type=int,
		help="Stop after this many chapters (useful for a small test run).",
	)
	parser.add_argument(
		"--show-browser",
		action="store_true",
		help="Show Chrome instead of running headlessly.",
	)
	parser.add_argument("--timeout", type=int, default=30)
	return parser.parse_args()


def create_driver(show_browser: bool) -> webdriver.Chrome:
	options = webdriver.ChromeOptions()
	if not show_browser:
		options.add_argument("--headless=new")
	options.add_argument("--no-sandbox")
	options.add_argument("--disable-dev-shm-usage")
	options.add_argument("--disable-gpu")
	options.add_argument("--remote-debugging-pipe")
	options.add_argument("--window-size=1280,1800")
	return webdriver.Chrome(options=options)


def chapter_number(url: str, fallback: int) -> str:
	match = re.search(r"/chapter-(\d+)(?:[/?#]|$)", url)
	return match.group(1) if match else str(fallback)


def add_chapter(document: Document, container, number: str) -> None:
	document.add_heading(f"Chapter {number}", level=1)
	paragraphs = container.find_elements(By.CSS_SELECTOR, "p")
	for paragraph in paragraphs:
		text = paragraph.text.strip()
		if text:
			document.add_paragraph(text)
	if not paragraphs:
		text = container.text.strip()
		if text:
			document.add_paragraph(text)


def find_next_button(driver: webdriver.Chrome):
	for selector in NEXT_SELECTORS:
		try:
			button = driver.find_element(By.CSS_SELECTOR, selector)
			if button.is_displayed() and button.is_enabled():
				return button
		except NoSuchElementException:
			continue

	for element in driver.find_elements(By.CSS_SELECTOR, "a, button"):
		try:
			label = element.text.strip().lower()
			if label in {"next", "next chapter", ">"}:
				if element.is_displayed() and element.is_enabled():
					return element
		except StaleElementReferenceException:
			continue
	return None


def scrape(args: argparse.Namespace) -> int:
	document = Document()
	driver = create_driver(args.show_browser)
	wait = WebDriverWait(driver, args.timeout)
	seen_urls: set[str] = set()
	chapters = 0

	try:
		driver.get(args.start_url)
		while args.max_chapters is None or chapters < args.max_chapters:
			current_url = driver.current_url
			if current_url in seen_urls:
				print(f"Stopping: chapter URL repeated: {current_url}", file=sys.stderr)
				break
			seen_urls.add(current_url)

			container = wait.until(EC.presence_of_element_located(CHAPTER_CONTAINER))
			number = chapter_number(current_url, chapters + 1)
			add_chapter(document, container, number)
			chapters += 1
			print(f"Copied chapter {number}: {current_url}")

			next_button = find_next_button(driver)
			if next_button is None:
				print("Stopping: no next chapter button found.")
				break

			old_url = current_url
			driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_button)
			driver.execute_script("arguments[0].click();", next_button)
			try:
				wait.until(lambda browser: browser.current_url != old_url)
			except TimeoutException:
				print("Stopping: next button did not navigate to a new chapter.", file=sys.stderr)
				break

		if chapters == 0:
			raise RuntimeError("No chapters were copied.")
		args.output.parent.mkdir(parents=True, exist_ok=True)
		document.save(args.output)
		print(f"Saved {chapters} chapter(s) to {args.output}")
		return 0
	finally:
		driver.quit()


if __name__ == "__main__":
	raise SystemExit(scrape(parse_args()))
