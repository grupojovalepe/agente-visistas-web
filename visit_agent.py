import json
import random
import time
import logging
import urllib.parse
from pathlib import Path
from typing import List

from playwright.sync_api import sync_playwright

CONFIG_FILE = Path(__file__).with_name("sites.json")
LOG_FILE = Path(__file__).with_name("visit_agent.log")
VISIT_MIN_INTERVAL = 300
VISIT_MAX_INTERVAL = 600
MAX_READ_STEPS = 6
MAX_MOUSE_MOVES = 5

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
]


def load_sites() -> List[str]:
    if not CONFIG_FILE.exists():
        logging.error("No se encontró sites.json. Agrega una lista de URLs en el archivo de configuración.")
        raise FileNotFoundError("sites.json no encontrado")

    with CONFIG_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)

    urls = data.get("sites", [])
    if not isinstance(urls, list) or not urls:
        logging.error("sites.json debe contener una lista de URLs bajo la clave 'sites'.")
        raise ValueError("sites.json inválido")

    return urls


def human_pause(min_seconds=2.0, max_seconds=6.0) -> None:
    delay = random.uniform(min_seconds, max_seconds)
    logging.info(f"Pausa humana: {delay:.2f}s")
    time.sleep(delay)


def get_hostname(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    return parsed.netloc.lower()


def is_internal_link(href: str, base_hostname: str) -> bool:
    if href.startswith("#") or href.startswith("mailto:") or href.startswith("tel:"):
        return False
    parsed = urllib.parse.urlparse(href)
    if parsed.scheme in ["http", "https"]:
        return parsed.netloc.lower() == base_hostname
    return True


def move_mouse_random(page) -> None:
    viewport = page.viewport_size or {"width": 1366, "height": 768}
    for _ in range(random.randint(2, MAX_MOUSE_MOVES)):
        x = random.randint(100, viewport["width"] - 100)
        y = random.randint(100, viewport["height"] - 100)
        duration = random.uniform(0.3, 1.2)
        page.mouse.move(x, y, steps=random.randint(10, 25))
        human_pause(0.2, duration)


def scroll_through_page(page) -> None:
    scroll_height = page.evaluate("() => document.body.scrollHeight") or 1000
    steps = random.randint(3, MAX_READ_STEPS)
    current = 0
    for _ in range(steps):
        current = min(scroll_height, current + random.randint(250, 600))
        page.evaluate(f"window.scrollTo({{ top: {current}, behavior: 'smooth' }})")
        human_pause(1.0, 3.0)
    if random.random() > 0.5:
        back_position = max(0, current - random.randint(150, 300))
        page.evaluate(f"window.scrollTo({{ top: {back_position}, behavior: 'smooth' }})")
        human_pause(0.8, 2.0)


def interact_with_page(page, base_url: str) -> None:
    page.wait_for_load_state("load", timeout=30000)
    human_pause(1.5, 4.0)

    move_mouse_random(page)
    scroll_through_page(page)
    human_pause(1.0, 3.0)

    links = page.query_selector_all("a[href]")
    internal_links = []
    hostname = get_hostname(base_url)
    for link in links:
        href = link.get_attribute("href")
        if href and is_internal_link(href, hostname):
            internal_links.append((link, href))

    if internal_links and random.random() > 0.4:
        link, href = random.choice(internal_links[: min(10, len(internal_links))])
        try:
            logging.info(f"Interacción: clic en enlace interno {href}")
            link.click(timeout=10000)
            page.wait_for_load_state("load", timeout=30000)
            human_pause(2.0, 4.5)
            move_mouse_random(page)
            scroll_through_page(page)
        except Exception as exc:
            logging.warning(f"No se pudo clicar un enlace: {exc}")

    forms = page.query_selector_all("form")
    if forms:
        logging.info(f"Se encontró {len(forms)} formulario(s), simular interacción ligera.")
        form = forms[0]
        fields = form.query_selector_all("input[type='text'], textarea")
        for field in fields[:2]:
            try:
                if not field.get_attribute("value"):
                    field.fill("Informacion" if field.get_attribute("type") != "email" else "test@example.com")
                    human_pause(0.5, 1.5)
            except Exception:
                pass
        try:
            submit = form.query_selector("button[type=submit], input[type=submit]")
            if submit:
                logging.info("Formulario detectado: no se envía automáticamente para evitar acciones no deseadas.")
        except Exception:
            pass


def visit_url(browser, url: str) -> None:
    logging.info(f"Visita iniciada: {url}")
    context = browser.new_context(
        user_agent=random.choice(USER_AGENTS),
        viewport={"width": 1366, "height": 768},
        locale="es-ES",
    )
    page = context.new_page()

    try:
        page.goto(url, timeout=45000)
        human_pause(2.0, 5.0)
        interact_with_page(page)
        human_pause(2.0, 6.0)
    except Exception as exc:
        logging.error(f"Error al visitar {url}: {exc}")
    finally:
        context.close()
        logging.info(f"Visita finalizada: {url}")


def main() -> None:
    urls = load_sites()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        for url in urls:
            visit_url(browser, url)
            human_pause(VISIT_MIN_INTERVAL, VISIT_MAX_INTERVAL)
        browser.close()


if __name__ == "__main__":
    main()
