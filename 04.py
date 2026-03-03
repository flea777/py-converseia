from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import re
import time

from selenium.webdriver.chrome.options import Options

chrome_options = Options()
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(options=chrome_options)
driver.maximize_window()
driver.get("https://www.ingresso.com/")

wait = WebDriverWait(driver, 10)

try:
    wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="rcc-confirm-button"]'))).click()
except:
    pass

try:
    button_other_location = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="radix-_r_b_"]/div/div[2]/button[2]')))
    button_other_location.click()
except:
    button_location_xpath = '//*[@id="header"]/div/div/div[1]/button'
    button_location = wait.until(EC.element_to_be_clickable((By.XPATH, button_location_xpath)))
    button_location.click()

state_select_xpath = '//*[@id="radix-_r_b_"]/div/div[1]/form/div/div[1]/select'
city_select_xpath = '//*[@id="radix-_r_b_"]/div/div[1]/form/div/div[2]/select'

state_select_element = wait.until(EC.element_to_be_clickable((By.XPATH, state_select_xpath)))
state_select = Select(state_select_element)

city_select_element = wait.until(EC.element_to_be_clickable((By.XPATH, city_select_xpath)))
city_select = Select(city_select_element)

state_select.select_by_visible_text("Pernambuco")
city_select.select_by_visible_text("Paulista")

button_confirm_xpath = '//*[@id="radix-_r_b_"]/div/div[1]/form/div/button'
button_confirm = wait.until(EC.element_to_be_clickable((By.XPATH, button_confirm_xpath)))
button_confirm.click()

wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".splide__slide")))
time.sleep(5)

slides = driver.find_elements(By.CSS_SELECTOR, ".splide__slide.is-visible")

if len(slides) >= 3:
    third_movie = slides[3]
    movie_link = third_movie.find_element(By.TAG_NAME, "a")
    movie_link.click()
    time.sleep(5)
else:
    print(f"Error: Only {len(slides)} movies found. Cannot select the 3rd movie.")
    driver.quit()
    exit(1)

wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".splide__list[id*='splide'][id*='-list']")))

tomorrow = datetime.now() + timedelta(days=1)
tomorrow_date = tomorrow.strftime("%d/%m")

date_slides = driver.find_elements(By.CSS_SELECTOR, ".splide__slide.is-visible")

date_found = False
for slide in date_slides:
    time.sleep(1)
    try:
        spans = slide.find_elements(By.TAG_NAME, "span")
        if len(spans) >= 2:
            date_text = spans[1].text.strip()
            if date_text == tomorrow_date:
                clickable_element = slide.find_element(By.CSS_SELECTOR, "div.cursor-pointer")
                clickable_element.click()
                date_found = True
                print(f"Tomorrow's date ({tomorrow_date}) selected successfully!")
                break
    except Exception as e:
        continue

if not date_found:
    print(f"Error: Tomorrow's date ({tomorrow_date}) not found in the carousel.")
    driver.quit()
    exit(1)

wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".bg-ing-neutral-600")))

html = driver.page_source

def extract_sessions(html):
    if isinstance(html, str):
        soup = BeautifulSoup(html, 'html.parser')
    else:
        soup = html
    
    sessions_by_cinema = []
    
    cinema_containers = soup.find_all('div', class_='bg-ing-neutral-600')
    
    for container in cinema_containers:
        cinema_name_elem = container.find('h2', class_='text-ing-neutral')
        if not cinema_name_elem:
            continue
            
        cinema_name = cinema_name_elem.get_text(strip=True)
        
        address_elem = container.find('span', class_='hidden')
        address = address_elem.get_text(strip=True) if address_elem else ""
        
        session_groups = container.find_all('div', class_='mb-6')
        
        cinema_sessions = []
        
        for group in session_groups:
            type_badge = group.find('div', class_='bg-ing-blue')
            session_type = type_badge.get_text(strip=True) if type_badge else "Normal"
            
            times = []
            session_links = group.find_all('a', href=lambda x: x and 'checkout.ingresso.com' in x)
            
            for link in session_links:
                time_span = link.find('span', {'data-testid': 'animated-label'})
                if time_span:
                    time = time_span.get_text(strip=True)
                    if re.match(r'^\d{2}:\d{2}$', time):
                        times.append(time)
            
            if times:
                cinema_sessions.append({
                    'type': session_type,
                    'times': sorted(times)
                })
        
        if not cinema_sessions:
            session_links = container.find_all('a', href=lambda x: x and 'checkout.ingresso.com' in x)
            times = []
            
            for link in session_links:
                time_span = link.find('span', {'data-testid': 'animated-label'})
                if time_span:
                    time = time_span.get_text(strip=True)
                    if re.match(r'^\d{2}:\d{2}$', time):
                        times.append(time)
            
            type_badge = container.find('div', class_='bg-ing-blue')
            session_type = type_badge.get_text(strip=True) if type_badge else "Normal"
            
            if times:
                cinema_sessions.append({
                    'type': session_type,
                    'times': sorted(times)
                })
        
        if cinema_sessions:
            sessions_by_cinema.append({
                'cinema': cinema_name,
                'address': address,
                'sessions': cinema_sessions
            })
    
    return sessions_by_cinema

def print_sessions(sessions):
    print("=" * 70)
    print("EXTRACTED CINEMA SESSIONS")
    print("=" * 70)
    print()
    
    if not sessions:
        print("No sessions found.")
        return
    
    for idx, cinema_data in enumerate(sessions, 1):
        print(f"CINEMA {idx}: {cinema_data['cinema']}")
        if cinema_data['address']:
            print(f"Address: {cinema_data['address']}")
        print()
        
        for session in cinema_data['sessions']:
            print(f"  Type: {session['type']}")
            print(f"  Times: {', '.join(session['times'])}")
            print()
        
        print("-" * 70)
        print()

sessions = extract_sessions(html)

print_sessions(sessions)

driver.quit()