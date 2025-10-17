# step1_alonhadat_homepage.py
import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


class AlonhadatHomepageHandler:
    def __init__(self):
        self.driver = None
        self.base_url = "https://alonhadat.com.vn"
        self.wait = None

    def setup_driver(self):
        """Khởi tạo selenium driver"""
        options = Options()

        # Tùy chọn để tránh bị phát hiện
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        # User agent để giả lập browser thật
        options.add_argument(
            '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        # Không chạy headless để người dùng có thể thao tác
        # options.add_argument('--headless')  # Bỏ dòng này

        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
        except Exception as e:
            print(f"❌ Lỗi khởi tạo Chrome driver: {e}")
            print("💡 Hãy đảm bảo Chrome đã được cài đặt")
            return False

        # Ẩn dấu hiệu automation
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        self.wait = WebDriverWait(self.driver, 10)
        return True

    def open_homepage(self):
        """Mở trang chủ và chờ người dùng thao tác"""
        print(f"🌐 Đang mở trang {self.base_url}...")

        try:
            self.driver.get(self.base_url)
            self.driver.maximize_window()  # Phóng to cửa sổ để dễ thao tác

            print("✅ Đã mở trang chủ Alo Nhà Đất!")
            print(f"\n{'=' * 60}")
            print("👤 HƯỚNG DẪN SỬ DỤNG")
            print(f"{'=' * 60}")
            print("1. 🔍 Hãy tự chọn các tiêu chí tìm kiếm trên trang web")
            print("2. 📍 Chọn khu vực/tỉnh thành bạn muốn tìm")
            print("3. 🏠 Chọn loại bất động sản (nếu muốn)")
            print("4. 💰 Chọn khoảng giá (nếu muốn)")
            print("5. 🔘 NHẤN NÚT TÌM KIẾM")
            print("6. ⏳ Tool sẽ tự động phát hiện và chuyển sang bước tiếp theo")
            print(f"{'=' * 60}")

            return True

        except Exception as e:
            print(f"❌ Lỗi khi mở trang chủ: {e}")
            return False

    def wait_for_search_action(self):
        """Chờ và phát hiện khi người dùng nhấn tìm kiếm"""
        print("👀 Đang theo dõi hành động của bạn...")

        initial_url = self.driver.current_url
        start_time = time.time()

        # Các selector có thể có của nút tìm kiếm
        search_button_selectors = [
            "input[type='submit']",
            "button[type='submit']",
            ".btn-search",
            ".search-btn",
            "button:contains('Tìm')",
            "input[value*='Tìm']",
            ".search-button",
            "#search-btn",
            ".btn-tim-kiem"
        ]

        print("🎯 Các cách tool có thể phát hiện bạn đã tìm kiếm:")
        print("   • URL thay đổi (chuyển sang trang kết quả)")
        print("   • Xuất hiện danh sách bất động sản")
        print("   • Trang reload với nội dung mới")

        while True:
            try:
                current_url = self.driver.current_url

                # Phương pháp 1: Phát hiện thay đổi URL
                if current_url != initial_url:
                    print("✅ Phát hiện URL đã thay đổi!")
                    print(f"🔗 URL mới: {current_url}")
                    return current_url

                # Phương pháp 2: Phát hiện xuất hiện kết quả tìm kiếm
                result_indicators = [
                    ".property-item",
                    ".product-item",
                    ".listing-item",
                    ".search-result",
                    ".property-list .item",
                    ".item-product",
                    ".list-product .item"
                ]

                for selector in result_indicators:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if len(elements) > 0:
                            print(f"✅ Phát hiện {len(elements)} kết quả tìm kiếm!")
                            return current_url
                    except:
                        continue

                # Phương pháp 3: Kiểm tra có loading indicator không
                loading_selectors = [".loading", ".spinner", ".ajax-loader"]
                for selector in loading_selectors:
                    try:
                        loading = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if loading.is_displayed():
                            print("⏳ Phát hiện trang đang loading...")
                            time.sleep(2)  # Chờ loading xong
                            continue
                    except:
                        pass

                # Hiển thị thông báo định kỳ
                elapsed_time = time.time() - start_time
                if elapsed_time > 0 and int(elapsed_time) % 30 == 0:
                    print(f"⏰ Đã chờ {int(elapsed_time)}s. Vẫn đang chờ bạn thực hiện tìm kiếm...")

                time.sleep(1)  # Kiểm tra mỗi giây

            except KeyboardInterrupt:
                print("\n⏹️ Người dùng dừng chương trình")
                return None

            except Exception as e:
                print(f"⚠️ Lỗi khi theo dõi: {e}")
                time.sleep(1)
                continue

    def verify_search_results(self):
        """Xác nhận trang kết quả có dữ liệu"""
        try:
            print("🔍 Đang xác nhận kết quả tìm kiếm...")

            # Chờ trang load hoàn toàn
            time.sleep(3)

            # Tìm các element chứa kết quả
            result_selectors = [
                ".property-item",
                ".product-item",
                ".listing-item",
                ".search-result",
                ".property-list .item",
                ".item-product",
                ".list-product .item",
                ".content-item",
                ".vip-item"
            ]

            total_results = 0
            found_selector = None

            for selector in result_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        total_results = len(elements)
                        found_selector = selector
                        break
                except:
                    continue

            if total_results > 0:
                print(f"✅ Tìm thấy {total_results} kết quả!")
                print(f"🎯 Selector được sử dụng: {found_selector}")

                # Kiểm tra có pagination không
                pagination_selectors = [".pagination", ".paging", ".page-nav"]
                has_pagination = False

                for selector in pagination_selectors:
                    try:
                        pagination = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if pagination:
                            has_pagination = True
                            print("📄 Phát hiện có phân trang")
                            break
                    except:
                        continue

                return {
                    'success': True,
                    'total_results': total_results,
                    'selector': found_selector,
                    'has_pagination': has_pagination,
                    'url': self.driver.current_url
                }
            else:
                print("⚠️ Không tìm thấy kết quả nào")

                # Kiểm tra có thông báo "không tìm thấy" không
                no_result_texts = ["không tìm thấy", "no result", "0 kết quả", "không có dữ liệu"]
                page_source = self.driver.page_source.lower()

                for text in no_result_texts:
                    if text in page_source:
                        print(f"❌ Phát hiện thông báo: '{text}'")
                        return {'success': False, 'reason': 'no_results'}

                # Có thể trang chưa load xong
                print("⏳ Trang có thể chưa load xong, thử lại...")
                time.sleep(5)
                return self.verify_search_results()  # Thử lại một lần

        except Exception as e:
            print(f"❌ Lỗi khi xác nhận kết quả: {e}")
            return {'success': False, 'reason': 'error', 'error': str(e)}

    def save_search_info(self, results_data):
        """Lưu thông tin tìm kiếm cho step 2"""
        search_info = {
            'results_url': results_data['url'],
            'item_selector': results_data['selector'],
            'total_results': results_data['total_results'],
            'has_pagination': results_data['has_pagination'],
            'timestamp': time.time(),
            'base_url': self.base_url,
            'method': 'manual_search'
        }

        try:
            with open('search_info.json', 'w', encoding='utf-8') as f:
                json.dump(search_info, f, ensure_ascii=False, indent=2)
            print("💾 Đã lưu thông tin tìm kiếm vào search_info.json")
            return True
        except Exception as e:
            print(f"❌ Lỗi khi lưu file: {e}")
            return False

    def keep_browser_open(self):
        """Giữ browser mở cho step 2"""
        print("🔄 Giữ browser mở để Step 2 sử dụng...")
        # Không đóng browser, để Step 2 sử dụng
        return True

    def close(self):
        """Đóng browser"""
        if self.driver:
            self.driver.quit()
            print("✅ Đã đóng browser")


def main():
    handler = AlonhadatHomepageHandler()

    print("""
╔══════════════════════════════════════════════════════════════╗
║                    🔍 STEP 1: MỞ TRANG TÌM KIẾM              ║
║                                                              ║
║  Tool sẽ mở browser, bạn tự chọn tiêu chí và nhấn tìm kiếm  ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # Khởi tạo driver
    print("🚀 Đang khởi tạo browser...")
    if not handler.setup_driver():
        print("❌ Không thể khởi tạo browser. Thoát...")
        return False

    try:
        # Mở trang chủ
        if not handler.open_homepage():
            print("❌ Không thể mở trang chủ")
            handler.close()
            return False

        # Chờ người dùng thực hiện tìm kiếm
        results_url = handler.wait_for_search_action()

        if not results_url:
            print("❌ Không phát hiện được hành động tìm kiếm")
            handler.close()
            return False

        print("⏳ Đang xác nhận kết quả...")

        # Xác nhận kết quả tìm kiếm
        results_data = handler.verify_search_results()

        if results_data['success']:
            # Lưu thông tin cho step 2
            if handler.save_search_info(results_data):
                print(f"\n{'=' * 60}")
                print("🎉 HOÀN THÀNH STEP 1!")
                print(f"{'=' * 60}")
                print("✅ Đã phát hiện kết quả tìm kiếm thành công")
                print(f"📊 Tìm thấy: {results_data['total_results']} kết quả")
                print(f"🎯 Selector: {results_data['selector']}")
                print(f"📄 Có phân trang: {'Có' if results_data['has_pagination'] else 'Không'}")
                print("💾 Thông tin đã lưu vào search_info.json")
                print(f"🔗 URL: {results_data['url']}")
                print("\n🚀 Sẵn sàng chạy Step 2!")

                # Giữ browser mở cho step 2
                handler.keep_browser_open()
                return True
            else:
                print("❌ Lỗi khi lưu thông tin")
                handler.close()
                return False
        else:
            print("❌ Không tìm thấy kết quả hợp lệ")
            print(f"   Lý do: {results_data.get('reason', 'unknown')}")

            # Hỏi có muốn thử lại không
            retry = input("🔄 Bạn có muốn thử lại với tìm kiếm khác? (y/n): ").lower()
            if retry == 'y':
                print("🔄 Thử lại... Hãy thực hiện tìm kiếm mới")
                return main()  # Gọi lại hàm main
            else:
                handler.close()
                return False

    except KeyboardInterrupt:
        print("\n⏹️ Người dùng dừng chương trình")
        handler.close()
        return False

    except Exception as e:
        print(f"\n❌ Lỗi không mong muốn: {str(e)}")
        handler.close()
        return False


if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Step 1 hoàn thành. Có thể chạy Step 2!")
    else:
        print("\n❌ Step 1 thất bại.")