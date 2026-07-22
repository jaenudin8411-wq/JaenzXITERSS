from flask import Flask, render_template, request, jsonify
import cloudscraper
import requests
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import os
import logging
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'sfl-bypass-2026'

logging.basicConfig(level=logging.INFO)

history = []

def bypass_cloudscraper(url):
    try:
        scraper = cloudscraper.create_scraper(
            browser={'browser': 'chrome', 'platform': 'windows', 'mobile': False}
        )
        resp = scraper.get(url, allow_redirects=True, timeout=25)
        final = resp.url

        if 'sfl.gl' in final or 'shortlink' in final:
            session = requests.Session()
            session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            go_resp = session.get(url + '/go', allow_redirects=True, timeout=15)
            final = go_resp.url

        return final, None
    except Exception as e:
        return None, str(e)

def bypass_selenium(url):
    try:
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')

        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
        driver.get(url)
        time.sleep(5)

        try:
            btn = driver.find_element('xpath', '//button[contains(text(), "Bypass") or contains(text(), "Skip")]')
            btn.click()
            time.sleep(3)
        except:
            pass

        final = driver.current_url
        driver.quit()
        return final, None
    except Exception as e:
        return None, str(e)

@app.route('/')
def index():
    return render_template('index.html', history=history)

@app.route('/bypass', methods=['POST'])
def bypass():
    data = request.get_json()
    url = data.get('url', '').strip()

    if not url:
        return jsonify({'error': 'URL kosong'}), 400

    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url

    result, err = bypass_cloudscraper(url)

    if not result or 'sfl.gl' in result:
        result, err = bypass_selenium(url)

    if result and 'sfl.gl' not in result:
        history.append({
            'original': url,
            'bypassed': result,
            'time': datetime.now().strftime('%H:%M:%S')
        })
        if len(history) > 20:
            history.pop(0)
        return jsonify({'success': True, 'result': result})

    return jsonify({'error': f'Gagal bypass: {err}'}), 500

@app.route('/history/clear', methods=['POST'])
def clear_history():
    history.clear()
    return jsonify({'success': True})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)