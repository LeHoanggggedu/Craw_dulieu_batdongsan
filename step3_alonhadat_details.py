# step3_alonhadat_details_fast.py
import sys
import time
import os
import json
import argparse
import random
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from step3_data_extractor import AlonhadatDataExtractor
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.action_chains import ActionChains


class FastAlonhadatDetailsCrawler:
    def __init__(self):
        self.driver = None
        self.extractor = None
        self.crawled_data = []
        self.failed_urls = []
        self.excel_file = 'alonhadat_data.xlsx'
        self.debug_file = 'step3_fast_debug.log'
        self.session_start_time = time.time()
        self.request_count = 0
        self.last_request_time = 0
        self.stats = {
            'current_page': 0,
            'total_urls_this_page': 0,
            'successful_urls_this_page': 0,
            'failed_urls_this_page': 0,
            'start_time': time.time()
        }

        # Fast mode parameters - reduced delays
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0'
        ]

    def log_debug(self, message):
        """Ghi log debug để troubleshoot"""
        try:
            with open(self.debug_file, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"[{timestamp}] {message}\n")
                f.flush()
        except:
            pass

    def get_fast_delay(self):
        """Fast delay - chỉ 0.5-2 giây"""
        return random.uniform(0.5, 2.0)

    def minimal_mouse_simulation(self):
        """Minimal mouse movements - chỉ scroll nhanh"""
        try:
            if not self.driver:
                return

            # Chỉ scroll nhanh 1-2 lần
            scroll_actions = [
                "window.scrollTo(0, 500);",
                "window.scrollTo(0, 1000);"
            ]

            # Chỉ scroll 1 lần
            self.driver.execute_script(random.choice(scroll_actions))
            time.sleep(0.3)  # Rất ngắn

        except Exception as e:
            self.log_debug(f"Minimal scroll error: {e}")

    def fast_delay_system(self):
        """Fast delay system - giảm delay xuống tối thiểu"""
        self.request_count += 1
        current_time = time.time()

        # Base delay rất nhỏ
        base_delay = random.uniform(0.5, 1.5)

        # Chỉ delay thêm nếu quá nhanh (< 0.5s)
        time_since_last = current_time - self.last_request_time
        if time_since_last < 0.5:
            base_delay += random.uniform(0.5, 1.0)

        # Long break giảm xuống và ít hơn - chỉ sau 50 requests
        if self.request_count % 50 == 0:
            long_break = random.uniform(5, 15)  # Giảm từ 30-90s xuống 5-15s
            self.log_debug(f"Fast long break: {long_break:.1f}s after {self.request_count} requests")
            print(f"😴 Fast break {long_break:.1f}s...")
            time.sleep(long_break)

        # Session break tăng lên 4-6 tiếng mới nghỉ và ngắn hơn
        session_duration = current_time - self.session_start_time
        if session_duration > random.randint(14400, 21600):  # 4-6 tiếng thay vì 2-3 tiếng
            session_break = random.uniform(60, 180)  # 1-3 phút thay vì 5-15 phút
            self.log_debug(f"Fast session break: {session_break:.1f}s after {session_duration / 3600:.1f}h")
            print(f"🛌 Fast session break {session_break / 60:.1f}min...")
            time.sleep(session_break)
            self.session_start_time = time.time()

        self.last_request_time = current_time
        return base_delay

    def setup_driver(self):
        """Khởi tạo Browser với cấu hình fast mode"""
        options = Options()

        # Anti-detection cơ bản
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        # Tối ưu tốc độ - tắt nhiều thứ hơn
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-plugins')
        options.add_argument('--disable-images')  # Tắt hình ảnh để tải nhanh hơn
        options.add_argument('--disable-javascript')  # Có thể tắt JS nếu không cần
        options.add_argument('--disable-css')  # Tắt CSS để nhanh hơn
        options.add_argument('--disable-web-security')
        options.add_argument('--disable-features=TranslateUI')
        options.add_argument('--disable-background-timer-throttling')
        options.add_argument('--disable-renderer-backgrounding')
        options.add_argument('--disable-backgrounding-occluded-windows')

        # Random User Agent (ít hơn)
        random_ua = random.choice(self.user_agents)
        options.add_argument(f'--user-agent={random_ua}')
        self.log_debug(f"Fast mode UA: {random_ua}")

        # Fixed window size để nhanh hơn
        options.add_argument('--window-size=1366,768')

        # Headless mode để nhanh hơn (tùy chọn)
        # options.add_argument('--headless')

        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)

            # Anti-detection tối thiểu
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            # Timeout ngắn hơn
            self.driver.set_page_load_timeout(15)  # Giảm từ 30s xuống 15s
            self.driver.implicitly_wait(3)  # Giảm từ 6s xuống 3s

            # Khởi tạo data extractor
            self.extractor = AlonhadatDataExtractor(self.driver)

            self.log_debug("Fast Browser khởi tạo thành công")
            print("✅ Fast Browser (Speed Optimized) đã sẵn sàng")
            return True

        except Exception as e:
            error_msg = f"Lỗi khởi tạo Fast Browser: {e}"
            self.log_debug(error_msg)
            print(f"❌ {error_msg}")
            return False

    def load_existing_data(self):
        """Load dữ liệu đã có từ Excel để tránh duplicate"""
        existing_urls = set()

        try:
            if os.path.exists(self.excel_file):
                df = pd.read_excel(self.excel_file, sheet_name='Properties')
                if 'links' in df.columns:
                    existing_urls = set(df['links'].dropna().tolist())

                    expected_columns = self.get_expected_columns()

                    for col in expected_columns:
                        if col not in df.columns:
                            df[col] = ''
                            self.log_debug(f"Thêm cột thiếu: {col}")

                    df = df[expected_columns]
                    self.crawled_data = df.to_dict('records')
                    self.log_debug(f"Fast loaded {len(existing_urls)} URLs từ Excel")
                    print(f"📊 Fast load {len(existing_urls)} URLs từ Excel")

        except Exception as e:
            error_msg = f"Lỗi load Excel: {e}"
            self.log_debug(error_msg)
            print(f"⚠️ {error_msg}")

        return existing_urls

    def get_expected_columns(self):
        """Trả về danh sách cột theo thứ tự"""
        return [
            'links', 'title', 'price', 'area', 'price_per_m2', 'house_direction',
            'house_type', 'frontage', 'way_in', 'bedroom', 'toilet', 'floors',
            'level', 'house_number', 'street', 'ward', 'district',
            'property_legal_document', 'date_submitted', 'phone', 'description'
        ]

    def save_to_excel(self):
        """Lưu dữ liệu vào Excel - fast version"""
        if not self.crawled_data:
            return False

        try:
            expected_columns = self.get_expected_columns()
            df = pd.DataFrame(self.crawled_data)

            for col in expected_columns:
                if col not in df.columns:
                    df[col] = ''

            df = df[expected_columns]

            # Fast phone formatting
            if 'phone' in df.columns:
                df['phone'] = df['phone'].astype(str).str.replace('.0$', '', regex=True).replace('nan', '')

            # Fast Excel writing - chỉ Properties sheet
            with pd.ExcelWriter(self.excel_file, engine='openpyxl', mode='w') as writer:
                df.to_excel(writer, sheet_name='Properties', index=False)

                # Fast phone formatting
                workbook = writer.book
                worksheet = writer.sheets['Properties']
                phone_col_index = expected_columns.index('phone') + 1

                for row in range(2, len(df) + 2):
                    cell = worksheet.cell(row=row, column=phone_col_index)
                    cell.number_format = '@'
                    if cell.value and str(cell.value) != 'nan':
                        cell.value = str(cell.value)

            print(f"💾 Fast save {len(self.crawled_data)} items")
            self.log_debug(f"Fast saved {len(self.crawled_data)} items")
            return True

        except Exception as e:
            error_msg = f"Lỗi lưu Excel: {e}"
            self.log_debug(error_msg)
            print(f"❌ {error_msg}")
            return False

    def process_detail_url(self, detail_url):
        """Xử lý một URL chi tiết với fast mode"""
        max_retries = 2
        attempt = 0

        # Fast delay
        delay = self.fast_delay_system()
        self.log_debug(f"Fast delay: {delay:.1f}s before {detail_url}")
        print(f"⚡ {delay:.1f}s...")
        time.sleep(delay)

        while attempt < max_retries:
            try:
                detail_url = detail_url.strip()
                if detail_url.startswith('http'):
                    detail_url = detail_url.encode('ascii', 'ignore').decode('ascii')

                self.log_debug(f"Fast attempt {attempt + 1}/{max_retries}: {detail_url}")

                # Clear cache nhanh
                if attempt > 0:
                    self.driver.delete_all_cookies()
                    time.sleep(0.5)  # Rất ngắn

                # Load trang nhanh
                start_load = time.time()
                self.driver.get(detail_url)

                # Minimal wait
                time.sleep(1)  # Giảm từ 2-4s xuống 1s

                # Fast page validation
                if not self.validate_page_loaded():
                    raise Exception("Trang không load")

                # Fast error check
                page_title = self.driver.title.lower()
                if any(error_keyword in page_title for error_keyword in ['404', 'error']):
                    raise Exception(f"Trang lỗi: {page_title}")

                # Fast element waiting
                try:
                    WebDriverWait(self.driver, 5).until(  # Giảm từ 12s xuống 5s
                        EC.any_of(
                            EC.presence_of_element_located((By.CSS_SELECTOR, 'div.property div.title h1')),
                            EC.presence_of_element_located((By.CSS_SELECTOR, '.property-title')),
                            EC.presence_of_element_located((By.CSS_SELECTOR, 'h1'))
                        )
                    )
                except TimeoutException:
                    if not self.driver.find_elements(By.TAG_NAME, 'body'):
                        raise Exception("Trang không load được body")

                # Minimal reading simulation
                self.minimal_mouse_simulation()

                # Extract dữ liệu nhanh
                property_data = self.extractor.extract_property_data(detail_url)
                if not property_data:
                    raise Exception("Extractor trả về None")

                if not self.validate_property_data(property_data):
                    raise Exception("Dữ liệu không hợp lệ")

                # Log fast success
                level_info = f"L:{property_data.get('level', '-')}"
                self.log_debug(f"✅ Fast extracted: {level_info}")

                # Minimal post delay
                time.sleep(0.2)

                return property_data

            except Exception as e:
                attempt += 1
                error_msg = str(e)
                self.log_debug(f"Fast attempt {attempt} failed: {error_msg}")

                if attempt == max_retries:
                    error_info = {
                        'url': detail_url,
                        'error': error_msg,
                        'attempt': attempt,
                        'page_number': self.stats['current_page'],
                        'timestamp': datetime.now().isoformat(),
                        'page_title': getattr(self.driver, 'title', 'Unknown') if self.driver else 'Unknown'
                    }
                    self.failed_urls.append(error_info)
                    return None
                else:
                    retry_delay = random.uniform(1, 3)  # Giảm retry delay
                    print(f"⏳ Fast retry: {retry_delay:.1f}s...")
                    time.sleep(retry_delay)

        return None

    def validate_page_loaded(self):
        """Fast page validation"""
        try:
            ready_state = self.driver.execute_script("return document.readyState")
            if ready_state != "complete":
                return False

            body_elements = self.driver.find_elements(By.TAG_NAME, 'body')
            if not body_elements:
                return False

            page_source_length = len(self.driver.page_source)
            if page_source_length < 500:  # Giảm yêu cầu từ 1000 xuống 500
                return False

            return True
        except:
            return False

    def validate_property_data(self, property_data):
        """Fast data validation"""
        if not property_data or not isinstance(property_data, dict):
            return False

        if not property_data.get('title') and not property_data.get('links'):
            return False

        title = property_data.get('title', '').strip()
        if len(title) < 3:  # Giảm yêu cầu từ 5 xuống 3
            return False

        return True

    def load_urls_from_file(self, urls_file):
        """Load URLs từ file"""
        try:
            if not os.path.exists(urls_file):
                print(f"❌ Không tìm thấy file URLs: {urls_file}")
                return None

            with open(urls_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            urls = data.get('urls', [])
            page_number = data.get('page_number', 0)

            self.log_debug(f"Fast loaded {len(urls)} URLs từ trang {page_number}")
            print(f"📁 Fast load {len(urls)} URLs từ trang {page_number}")

            return {
                'urls': urls,
                'page_number': page_number,
                'urls_count': len(urls)
            }

        except Exception as e:
            error_msg = f"Lỗi đọc file URLs: {e}"
            self.log_debug(error_msg)
            print(f"❌ {error_msg}")
            return None

    def process_page_urls(self, page_number, urls_file):
        """Xử lý toàn bộ URLs của 1 trang với fast mode"""

        print(f"\n{'=' * 70}")
        print(f"⚡ STEP 3: FAST MODE - XỬ LÝ TRANG {page_number}")
        print(f"{'=' * 70}")
        print(f"⚡ Tốc độ: Delay 0.5-2s (thay vì 2-12s)")
        print(f"⚡ Tối ưu: Tắt images, CSS, JS không cần thiết")
        print(f"⚡ Break: Chỉ nghỉ sau 50 requests (thay vì 20-30)")
        print(f"⚡ Session: 4-6h mới nghỉ session (thay vì 2-3h)")

        # Load URLs từ file
        url_data = self.load_urls_from_file(urls_file)
        if not url_data:
            return False

        urls = url_data['urls']
        self.stats['current_page'] = page_number
        self.stats['total_urls_this_page'] = len(urls)
        self.stats['successful_urls_this_page'] = 0
        self.stats['failed_urls_this_page'] = 0
        self.stats['start_time'] = time.time()

        # Setup fast browser
        if not self.setup_driver():
            return False

        # Load existing data
        existing_urls = self.load_existing_data()
        self.failed_urls = []

        print(f"⚡ Bắt đầu FAST CRAWL {len(urls)} URLs...")

        try:
            # Process từng URL nhanh
            for i, url in enumerate(urls, 1):
                try:
                    # Skip nếu đã xử lý
                    if url in existing_urls:
                        print(f"⏭️ {i:2d}/{len(urls)}: Skip - {url[:60]}...")
                        continue

                    print(f"⚡ {i:2d}/{len(urls)}: Fast #{self.request_count + 1} - {url[:60]}...")

                    # Fast process URL
                    property_data = self.process_detail_url(url)

                    if property_data:
                        self.crawled_data.append(property_data)
                        self.stats['successful_urls_this_page'] += 1
                        existing_urls.add(url)

                        title = property_data.get('title', 'No title')[:25]
                        level = property_data.get('level', '')
                        house_type = property_data.get('house_type', '')[:12]

                        level_display = f"L:{level}" if level else "L:-"
                        print(f"✅ {i:2d}/{len(urls)}: OK - {title} | {level_display} | {house_type}")
                    else:
                        self.stats['failed_urls_this_page'] += 1
                        print(f"❌ {i:2d}/{len(urls)}: Failed")

                    # Fast save - mỗi 5 items
                    if i % 5 == 0:
                        self.save_to_excel()
                        print(f"💾 Fast save ({i}/{len(urls)})")

                    # Fast progress report - mỗi 15 URLs
                    if i % 15 == 0:
                        current_success_rate = (self.stats['successful_urls_this_page'] / i) * 100
                        elapsed_minutes = (time.time() - self.stats['start_time']) / 60
                        avg_speed = i / elapsed_minutes if elapsed_minutes > 0 else 0
                        print(f"📊 Fast Progress: {i}/{len(urls)} | Success: {current_success_rate:.1f}% | {elapsed_minutes:.1f}min | {avg_speed:.1f} URLs/min")

                except Exception as e:
                    self.stats['failed_urls_this_page'] += 1
                    print(f"❌ {i:2d}/{len(urls)}: Error - {e}")
                    time.sleep(0.5)  # Fast error recovery

            # Final fast save
            if self.stats['successful_urls_this_page'] > 0:
                self.save_to_excel()
                print("💾 Final fast save complete")

            # Fast report
            runtime = (time.time() - self.stats['start_time']) / 60
            success_rate = (self.stats['successful_urls_this_page'] / max(self.stats['total_urls_this_page'], 1)) * 100
            avg_speed = self.stats['total_urls_this_page'] / runtime if runtime > 0 else 0

            print(f"\n📊 FAST MODE RESULTS - TRANG {page_number}:")
            print(f"   ✅ Success: {self.stats['successful_urls_this_page']}/{self.stats['total_urls_this_page']} ({success_rate:.1f}%)")
            print(f"   ❌ Failed: {self.stats['failed_urls_this_page']}")
            print(f"   ⚡ Time: {runtime:.1f} min")
            print(f"   🚀 Speed: {avg_speed:.1f} URLs/min")
            print(f"   📁 Total data: {len(self.crawled_data)} items")
            print(f"   ⚡ Fast requests: {self.request_count}")

            return self.stats['successful_urls_this_page'] > 0

        except Exception as e:
            error_msg = f"Lỗi fast mode trang {page_number}: {e}"
            self.log_debug(error_msg)
            print(f"❌ {error_msg}")
            return False

        finally:
            if self.driver:
                try:
                    self.driver.quit()
                    print("🔒 Fast Browser closed")
                except:
                    pass

    def close(self):
        """Cleanup"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass


def main():
    """Main function để chạy Step 3 fast mode"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--page', type=int, help='Page number to process')
    parser.add_argument('--urls-file', default='page_urls_batch.json', help='Path to URLs file')
    args = parser.parse_args()

    # Nếu không có --page, thử đọc từ file URLs
    if not args.page:
        try:
            with open(args.urls_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                args.page = data.get('page_number', 1)
                print(f"📖 Auto-read page number: {args.page}")
        except Exception as e:
            print(f"❌ Không thể đọc page number từ {args.urls_file}: {e}")
            return False

    print(f"""
╔══════════════════════════════════════════════════════════════════╗
║                    ⚡ STEP 3: FAST MODE CRAWLER v1.0            ║
║                         (SPEED OPTIMIZED)                       ║
║                                                                  ║
║  File: {args.urls_file:<20} │ Trang: {args.page:2d}                        ║
║  ⚡ Delay: 0.5-2s (giảm từ 2-12s)                              ║
║  ⚡ Break: Sau 50 requests (thay vì 20-30)                     ║
║  ⚡ Session: 4-6h break (thay vì 2-3h)                         ║
║  ⚡ Tối ưu: Tắt images, CSS, JS không cần                      ║
║  ⚡ Timeout: 15s load, 5s wait (giảm từ 30s, 12s)             ║
║  📊 Report: Mỗi 15 URLs với tốc độ URLs/min                    ║
╚══════════════════════════════════════════════════════════════════╝
    """)

    processor = FastAlonhadatDetailsCrawler()

    try:
        success = processor.process_page_urls(args.page, args.urls_file)

        if success:
            print(f"\n🎉 FAST MODE HOÀN THÀNH TRANG {args.page}!")
            print(f"⚡ Tốc độ tăng đáng kể với delay tối thiểu")
            print(f"📊 Kiểm tra file {processor.excel_file}")
            return True
        else:
            print(f"\n❌ Fast mode thất bại trang {args.page}")
            return False

    except KeyboardInterrupt:
        print(f"\n⏹️ Người dùng dừng Fast Mode")
        return False

    except Exception as e:
        print(f"\n❌ Lỗi không mong muốn: {e}")
        return False

    finally:
        processor.close()


if __name__ == "__main__":
    success = main()
    if success:
        print("\n" + "=" * 80)
        print("🏆 FAST MODE HOÀN THÀNH!")
        print("⚡ Tốc độ: Delay 0.5-2s, break ít hơn, timeout ngắn")
        print("⚡ Tối ưu: Tắt images, CSS, JS không cần thiết")
        print("📊 Tracking: URLs/min để theo dõi performance")
        print("=" * 80)
    else:
        print("\n" + "=" * 80)
        print("❌ FAST MODE CÓ VẤN ĐỀ")
        print("💡 Có thể cần điều chỉnh network hoặc target site")
        print("=" * 80)

    sys.exit(0 if success else 1)