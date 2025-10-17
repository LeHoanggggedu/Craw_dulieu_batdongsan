# step2_alonhadat_listings_simplified.py
import time
import json
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


class AlonhadatListingsCrawler:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.base_url = "https://alonhadat.com.vn"
        self.progress_file = 'step2_progress.json'
        self.urls_output_file = 'page_urls_batch.json'

    def load_search_info(self):
        """Đọc thông tin từ step 1"""
        try:
            with open('search_info.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("❌ Không tìm thấy file search_info.json. Vui lòng chạy Step 1 trước.")
            return None
        except json.JSONDecodeError:
            print("❌ File search_info.json bị lỗi format.")
            return None

    def setup_driver(self):
        """Khởi tạo Browser - Simplified for Step 2 only"""
        options = Options()

        # Basic optimization
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        # Resource optimization
        options.add_argument('--disable-images')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-plugins')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')

        # Simple user agent
        options.add_argument(
            '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.wait = WebDriverWait(self.driver, 10)

            print("✅ Step 2 Browser sẵn sàng")
            return True
        except Exception as e:
            print(f"❌ Lỗi khởi tạo Browser: {e}")
            return False

    def load_progress(self):
        """Đọc tiến trình từ file JSON"""
        try:
            if os.path.exists(self.progress_file):
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    progress = json.load(f)
                    print(f"📊 Load progress: Trang {progress.get('current_page', 1)}, "
                          f"Status: {progress.get('status', 'unknown')}")
                    return progress
            else:
                # Tạo progress mới
                progress = {
                    'current_page': 1,
                    'total_pages': None,
                    'last_crawled_page': 0,
                    'status': 'ready',
                    'last_updated': time.strftime('%Y-%m-%d %H:%M:%S'),
                    'total_urls_collected': 0
                }
                self.save_progress(progress)
                return progress
        except Exception as e:
            print(f"⚠️ Lỗi đọc progress: {e}")
            return {
                'current_page': 1,
                'total_pages': None,
                'last_crawled_page': 0,
                'status': 'error',
                'last_updated': time.strftime('%Y-%m-%d %H:%M:%S'),
                'total_urls_collected': 0
            }

    def save_progress(self, progress_data):
        """Lưu tiến trình vào file JSON"""
        try:
            progress_data['last_updated'] = time.strftime('%Y-%m-%d %H:%M:%S')
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(progress_data, f, ensure_ascii=False, indent=2)
            print(f"💾 Đã lưu progress: Trang {progress_data.get('current_page')}")
        except Exception as e:
            print(f"⚠️ Lỗi lưu progress: {e}")

    def save_urls_batch(self, urls, page_number, progress_data):
        """Lưu batch URLs vào file để Step 3 xử lý sau"""
        try:
            batch_data = {
                'page_number': page_number,
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'urls_count': len(urls),
                'urls': urls,
                'status': 'ready_for_step3',
                'progress_snapshot': progress_data.copy()
            }

            with open(self.urls_output_file, 'w', encoding='utf-8') as f:
                json.dump(batch_data, f, ensure_ascii=False, indent=2)

            print(f"💾 Đã lưu batch {len(urls)} URLs trang {page_number} vào {self.urls_output_file}")
            return True
        except Exception as e:
            print(f"❌ Lỗi lưu URLs batch: {e}")
            return False

    def generate_page_url(self, base_url, page_number):
        """Tạo URL cho trang cụ thể"""
        try:
            if page_number == 1:
                return base_url
            else:
                if base_url.endswith('.html'):
                    return base_url[:-5] + f'/trang--{page_number}.html'
                else:
                    return base_url + f'/trang--{page_number}.html'
        except Exception as e:
            print(f"❌ Lỗi tạo URL trang {page_number}: {e}")
            return None

    def go_to_page(self, page_url):
        """Chuyển đến trang cụ thể"""
        try:
            print(f"🔗 Chuyển đến: {page_url}")
            self.driver.get(page_url)
            time.sleep(1)

            if "404" in self.driver.title or "not found" in self.driver.title.lower():
                print("❌ Trang không tồn tại (404)")
                return False

            return True
        except Exception as e:
            print(f"❌ Lỗi chuyển trang: {e}")
            return False

    def get_total_pages_info(self):
        """Xác định tổng số trang từ pagination"""
        try:
            pagination_selectors = [
                '.pagination .page-numbers:last-child',
                '.paging .page:last-child',
                '.page-nav .last',
                '.pagination li:last-child a',
                '.paging a:last-child'
            ]

            for selector in pagination_selectors:
                try:
                    last_page_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    page_text = last_page_elem.text.strip()
                    if page_text.isdigit():
                        total_pages = int(page_text)
                        print(f"📊 Phát hiện có {total_pages} trang")
                        return total_pages
                except:
                    continue

            # Fallback: regex search
            import re
            page_source = self.driver.page_source.lower()
            patterns = [r"trang \d+/(\d+)", r"page \d+ of (\d+)"]

            for pattern in patterns:
                matches = re.findall(pattern, page_source)
                if matches:
                    try:
                        total_pages = int(matches[0])
                        print(f"📊 Phát hiện có {total_pages} trang (từ text)")
                        return total_pages
                    except:
                        continue

            print("⚠️ Không xác định được tổng số trang")
            return None

        except Exception as e:
            print(f"⚠️ Lỗi xác định tổng trang: {e}")
            return None

    def get_detail_links_from_page(self):
        """Lấy detail links từ trang listings hiện tại"""
        detail_links = []

        try:
            print("🔍 Đang tìm kiếm links chi tiết...")

            primary_selectors = [
                '.content-item .ct_title a[href]',
                '.ct_title a[href]',
                '.content-item a[href*=".html"]',
                '.item .ct_title a',
                '.list-property-box .content-item a[href]'
            ]

            for i, selector in enumerate(primary_selectors):
                try:
                    print(f"   Thử selector {i + 1}: {selector}")
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    print(f"   Tìm thấy {len(elements)} elements")

                    for elem in elements:
                        try:
                            href = elem.get_attribute('href')
                            if href and self.is_detail_page_url(href):
                                if href.startswith('/'):
                                    href = self.base_url + href

                                if href not in detail_links:
                                    detail_links.append(href)

                        except Exception:
                            continue

                    if detail_links:
                        print(f"   🎯 Selector {i + 1} thành công với {len(detail_links)} links")
                        break

                except Exception:
                    continue

            # Backup selectors nếu primary thất bại
            if not detail_links:
                backup_selectors = [
                    'a[href*="/nha-dat/"]',
                    'a[href*=".html"]',
                    '.item-title a',
                    '.property-title a'
                ]

                for selector in backup_selectors:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        for elem in elements:
                            href = elem.get_attribute('href')
                            if href and self.is_detail_page_url(href):
                                if href.startswith('/'):
                                    href = self.base_url + href
                                if href not in detail_links:
                                    detail_links.append(href)
                    except:
                        continue

            # Clean và validate
            detail_links = list(set(detail_links))
            detail_links = [url for url in detail_links if self.is_detail_page_url(url)]

            print(f"🔍 Tìm thấy {len(detail_links)} detail links từ trang hiện tại")
            return detail_links

        except Exception as e:
            print(f"❌ Lỗi lấy detail links: {e}")
            return []

    def is_detail_page_url(self, url):
        """Kiểm tra URL có phải trang chi tiết không"""
        try:
            if not url or not isinstance(url, str):
                return False

            url = url.strip().lower()

            exclude_patterns = [
                '/trang--', '/tim-kiem', '/dang-tin', '/lien-he',
                'javascript:', '#', '.css', '.js', '.jpg', '.png', '.gif',
                '/rss', '/feed', '/sitemap', 'mailto:', 'tel:',
                '/dang-nhap', '/dang-ky'
            ]

            for exclude in exclude_patterns:
                if exclude in url:
                    return False

            detail_patterns = [
                '.html',
                '/nha-dat/',
                '/can-ban/',
                '/can-thue/',
                'alonhadat.com.vn/nha-dat',
                'alonhadat.com.vn/can-ban',
                'alonhadat.com.vn/can-thue'
            ]

            for pattern in detail_patterns:
                if pattern in url:
                    return True

            return False

        except Exception:
            return False

    def crawl_single_page(self, search_info):
        """
        MAIN LOGIC: Crawl MỘT trang duy nhất
        - Đọc progress
        - Crawl trang hiện tại
        - Lưu URLs batch
        - Update progress
        - Thoát (để external controller gọi lại)
        """
        base_url = search_info['results_url']

        # Load progress
        progress = self.load_progress()
        current_page = progress['current_page']

        print(f"\n{'=' * 60}")
        print(f"🎯 CRAWL TRANG {current_page}")
        print(f"{'=' * 60}")

        # Setup browser
        if not self.setup_driver():
            return False

        try:
            # Tạo URL cho trang hiện tại
            if current_page == 1:
                page_url = base_url
            else:
                page_url = self.generate_page_url(base_url, current_page)
                if not page_url:
                    print("❌ Không thể tạo URL cho trang này")
                    return False

            # Navigate đến trang
            if not self.go_to_page(page_url):
                print("❌ Không thể truy cập trang này")
                progress['status'] = f'error_page_{current_page}'
                self.save_progress(progress)
                return False

            # Lấy tổng số trang (chỉ lần đầu)
            if progress['total_pages'] is None:
                total_pages = self.get_total_pages_info()
                progress['total_pages'] = total_pages

            # Crawl links từ trang hiện tại
            print(f"🔍 Đang crawl links từ trang {current_page}")
            detail_links = self.get_detail_links_from_page()

            if not detail_links:
                print(f"⚠️ Trang {current_page} không có links")
                progress['status'] = f'empty_page_{current_page}'
                self.save_progress(progress)
                return False

            print(f"✅ Crawl thành công {len(detail_links)} links từ trang {current_page}")

            # Lưu URLs batch
            if not self.save_urls_batch(detail_links, current_page, progress):
                print("❌ Lỗi lưu URLs batch")
                progress['status'] = f'save_error_page_{current_page}'
                self.save_progress(progress)
                return False

            # Update progress
            progress['last_crawled_page'] = current_page
            progress['current_page'] = current_page + 1
            progress['total_urls_collected'] += len(detail_links)
            progress['status'] = 'page_completed'

            # Kiểm tra đã hết trang chưa
            if progress['total_pages'] and current_page >= progress['total_pages']:
                progress['status'] = 'all_pages_completed'
                print(f"🎉 Đã crawl hết tất cả {progress['total_pages']} trang!")

            self.save_progress(progress)

            print(f"✅ Hoàn thành trang {current_page}")
            print(f"📊 Tổng URLs đã thu thập: {progress['total_urls_collected']}")

            if progress['status'] != 'all_pages_completed':
                print(f"➡️ Trang tiếp theo: {current_page + 1}")

            return True

        except Exception as e:
            print(f"❌ Lỗi crawl trang {current_page}: {e}")
            progress['status'] = f'error_page_{current_page}'
            self.save_progress(progress)
            return False

        finally:
            self.close_driver()

    def close_driver(self):
        """Đóng browser"""
        if self.driver:
            try:
                self.driver.quit()
                self.driver = None
                self.wait = None
                print("✅ Browser đã đóng")
            except Exception as e:
                print(f"⚠️ Lỗi đóng browser: {e}")

    def get_current_status(self):
        """Lấy thông tin trạng thái hiện tại"""
        progress = self.load_progress()
        return {
            'current_page': progress.get('current_page', 1),
            'last_crawled_page': progress.get('last_crawled_page', 0),
            'total_pages': progress.get('total_pages'),
            'status': progress.get('status', 'unknown'),
            'total_urls_collected': progress.get('total_urls_collected', 0),
            'is_completed': progress.get('status') == 'all_pages_completed',
            'has_pending_batch': os.path.exists(self.urls_output_file)
        }


def main():
    print("""
╔══════════════════════════════════════════════════════════╗
║           📋 STEP 2: SIMPLIFIED LISTINGS CRAWLER         ║
║                                                          ║
║  🎯 Crawl MỘT trang → Lưu batch URLs → Thoát           ║
║  📊 External controller sẽ gọi lại để tiếp tục          ║
║  💾 Progress được lưu để resume                          ║
╚══════════════════════════════════════════════════════════╝
    """)

    crawler = AlonhadatListingsCrawler()

    # Đọc search info
    search_info = crawler.load_search_info()
    if not search_info:
        return False

    print(f"🔍 Thông tin tìm kiếm:")
    print(f"   📍 URL: {search_info['results_url']}")

    # Hiển thị trạng thái hiện tại
    status = crawler.get_current_status()
    print(f"\n📊 Trạng thái hiện tại:")
    print(f"   📄 Trang hiện tại: {status['current_page']}")
    print(f"   ✅ Trang đã crawl: {status['last_crawled_page']}")
    print(f"   📊 Tổng trang: {status['total_pages'] or 'Chưa xác định'}")
    print(f"   🔄 Status: {status['status']}")
    print(f"   📎 URLs đã thu thập: {status['total_urls_collected']}")

    if status['is_completed']:
        print("\n🎉 Đã crawl hết tất cả các trang!")
        return True

    if status['has_pending_batch']:
        print(f"\n⚠️ Có batch URLs pending trong file {crawler.urls_output_file}")
        print("💡 Nên chạy Step 3 trước khi tiếp tục Step 2")

    try:
        # Crawl một trang duy nhất
        success = crawler.crawl_single_page(search_info)

        if success:
            print(f"\n✅ STEP 2 - Hoàn thành 1 trang!")
            print(f"📄 File batch URLs: {crawler.urls_output_file}")
            print(f"📊 File progress: {crawler.progress_file}")
            return True
        else:
            print(f"\n❌ Step 2 - Thất bại")
            return False

    except KeyboardInterrupt:
        print(f"\n⏹️ Người dùng dừng Step 2")
        return False

    except Exception as e:
        print(f"\n❌ Lỗi không mong muốn: {e}")
        return False


if __name__ == "__main__":
    success = main()
    if success:
        print("\n" + "=" * 60)
        print("🏆 STEP 2 - MỘT TRANG HOÀN THÀNH!")
        print("=" * 60)
        print("📋 Batch URLs đã được lưu")
        print("🎯 External controller có thể gọi Step 3")
        print("🔄 Sau đó gọi lại Step 2 cho trang tiếp theo")
    else:
        print("\n" + "=" * 60)
        print("❌ STEP 2 CÓ VẤN ĐỀ")
        print("=" * 60)
        print("📋 Kiểm tra file progress để debug")