import subprocess
import sys
import os
import time
import threading
import signal
from queue import Queue
import json

def check_requirements():
    """Kiểm tra các thư viện cần thiết"""
    required_packages = [
        'selenium', 'beautifulsoup4', 'requests',
        'pandas', 'openpyxl', 'webdriver-manager'
    ]

    missing_packages = []
    for package in required_packages:
        try:
            if package == 'beautifulsoup4':
                import bs4
            elif package == 'webdriver-manager':
                import webdriver_manager
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        print("❌ Các package sau chưa được cài đặt:")
        for pkg in missing_packages:
            print(f"  - {pkg}")
        print(f"\nCài đặt bằng lệnh:")
        print(f"pip install {' '.join(missing_packages)}")

        install_now = input("\n🤖 Tự động cài đặt các package? (y/n): ").lower()
        if install_now == 'y':
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing_packages)
                print("✅ Đã cài đặt thành công các package!")
            except subprocess.CalledProcessError:
                print("❌ Cài đặt thất bại. Vui lòng cài thủ công.")
                return False
        else:
            return False

    return True


def run_step_with_output(step_name, step_file, args=None):
    """Chạy step và theo dõi output real-time"""
    print(f"\n{'=' * 60}")
    print(f"🚀 ĐANG CHẠY {step_name}")
    print(f"{'=' * 60}")

    process = None
    try:
        cmd = [sys.executable, step_file]
        if args:
            cmd.extend(args)

        # Khởi tạo process
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True
        )

        print(f"📋 Process started with PID: {process.pid}")

        # Real-time output monitoring
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                print(output.strip())

        return_code = process.poll()

        if return_code == 0:
            print(f"✅ {step_name} hoàn thành thành công!")
            return True
        else:
            print(f"❌ {step_name} thất bại với exit code: {return_code}")
            return False

    except KeyboardInterrupt:
        print(f"\n⏹️ Người dùng dừng {step_name}...")
        if process:
            try:
                # Gửi interrupt signal cho process
                print("📤 Đang gửi interrupt signal...")
                process.send_signal(signal.SIGINT if hasattr(signal, 'SIGINT') else signal.SIGTERM)

                # Đợi process kết thúc gracefully
                try:
                    return_code = process.wait(timeout=30)
                    print(f"✅ {step_name} đã dừng gracefully với code: {return_code}")
                    return True
                except subprocess.TimeoutExpired:
                    print("⚠️ Timeout, force terminate...")
                    process.terminate()
                    try:
                        process.wait(timeout=5)
                        print("✅ Process terminated")
                        return True
                    except subprocess.TimeoutExpired:
                        print("🔪 Force kill process...")
                        process.kill()
                        return True

            except Exception as e:
                print(f"❌ Lỗi khi dừng process: {e}")
                return False
        return True

    except FileNotFoundError:
        print(f"❌ Không tìm thấy file {step_file}")
        return False
    except Exception as e:
        print(f"❌ Lỗi không mong muốn: {e}")
        return False
    finally:
        if process and process.poll() is None:
            try:
                process.terminate()
                process.wait(timeout=5)
            except:
                try:
                    process.kill()
                except:
                    pass


def check_step2_status():
    """Kiểm tra trạng thái Step 2"""
    try:
        if os.path.exists('step2_progress.json'):
            with open('step2_progress.json', 'r', encoding='utf-8') as f:
                progress = json.load(f)
                return {
                    'current_page': progress.get('current_page', 1),
                    'last_crawled_page': progress.get('last_crawled_page', 0),
                    'total_pages': progress.get('total_pages'),
                    'status': progress.get('status', 'unknown'),
                    'is_completed': progress.get('status') == 'all_pages_completed',
                    'has_batch': os.path.exists('page_urls_batch.json')
                }
        else:
            return {
                'current_page': 1,
                'status': 'not_started',
                'is_completed': False,
                'has_batch': False
            }
    except Exception as e:
        print(f"⚠️ Lỗi đọc Step 2 status: {e}")
        return {'status': 'error', 'is_completed': False, 'has_batch': False}


def check_batch_file():
    """Kiểm tra file batch URLs"""
    try:
        if os.path.exists('page_urls_batch.json'):
            with open('page_urls_batch.json', 'r', encoding='utf-8') as f:
                batch_data = json.load(f)
                return {
                    'page_number': batch_data.get('page_number'),
                    'urls_count': batch_data.get('urls_count', 0),
                    'status': batch_data.get('status')
                }
    except:
        pass
    return None


def cleanup_temp_files():
    """Dọn dẹp các file tạm"""
    temp_files = [
        'search_info.json',
        'step2_progress.json',
        'page_urls_batch.json',
        'workflow_controller.log'
    ]

    # Các file có thể xóa (optional)
    optional_files = [
        'alonhadat_data.xlsx',
    ]

    cleaned = 0
    for file in temp_files:
        if os.path.exists(file):
            try:
                os.remove(file)
                print(f"🗑️ Đã xóa {file}")
                cleaned += 1
            except Exception as e:
                print(f"❌ Không thể xóa {file}: {e}")

    # Hỏi user có muốn xóa data files không
    for file in optional_files:
        if os.path.exists(file):
            delete_data = input(f"🗑️ Xóa file dữ liệu {file}? (y/n): ").lower()
            if delete_data == 'y':
                try:
                    os.remove(file)
                    print(f"🗑️ Đã xóa {file}")
                    cleaned += 1
                except Exception as e:
                    print(f"❌ Không thể xóa {file}: {e}")

    if cleaned == 0:
        print("ℹ️ Không có file tạm nào để dọn dẹp")
    else:
        print(f"✅ Đã dọn dẹp {cleaned} files")


def run_full_workflow():
    """Chạy toàn bộ workflow: Step1 → (Step2 → Step3) loop"""

    # Step 1: Homepage search
    print("\n" + "=" * 70)
    print("🎯 BƯỚC 1: TÌM KIẾM THEO KHU VỰC")
    print("=" * 70)

    if not run_step_with_output("STEP 1: Tìm kiếm theo khu vực", "step1_alonhadat_homepage.py"):
        print("❌ Step 1 thất bại. Dừng quy trình.")
        return False

    print("\n✅ Step 1 hoàn thành. Bắt đầu vòng lặp Step2 ↔ Step3...")
    time.sleep(2)

    # Main loop: Step2 ↔ Step3
    cycle_count = 0
    max_cycles = 1000  # Giới hạn để tránh vòng lặp vô tận

    print("\n" + "=" * 70)
    print("🔄 BẮT ĐẦU VÒNG LẶP: STEP2 ↔ STEP3")
    print("=" * 70)
    print(
        "📋 Flow: Step2 crawl 1 trang → tự ngắt → Main gọi Step3 → Step3 xử lý batch → tự ngắt → Main gọi Step2 tiếp...")
    print("⏰ Mỗi cycle có thể mất 5-15 phút tùy số lượng URLs")
    print("💾 Dữ liệu được lưu real-time vào alonhadat_data.xlsx")
    print("⚠️ Nhấn Ctrl+C để dừng toàn bộ workflow")
    print("=" * 70)

    try:
        while cycle_count < max_cycles:
            cycle_count += 1

            # Kiểm tra trạng thái Step 2
            step2_status = check_step2_status()

            print(f"\n🔄 === CYCLE {cycle_count} ===")
            print(f"📊 Step 2 Status: {step2_status['status']}")
            print(f"📄 Trang hiện tại: {step2_status.get('current_page', 'unknown')}")

            # Kiểm tra đã hoàn thành chưa
            if step2_status['is_completed']:
                print("🎉 ĐÃ CRAWL HẾT TẤT CẢ TRANG!")
                break

            # Kiểm tra có batch URLs pending từ lần trước không
            batch_info = check_batch_file()
            if batch_info:
                print(f"📦 Có batch URLs pending: Trang {batch_info['page_number']}, {batch_info['urls_count']} URLs")

                # Chạy Step 3 trước để xử lý batch pending
                print(f"\n🏡 CHẠY STEP 3: Xử lý batch trang {batch_info['page_number']}")
                step3_success = run_step_with_output(
                    f"STEP 3: Crawl chi tiết trang {batch_info['page_number']}",
                    "step3_alonhadat_details.py",
                    ['--page', str(batch_info['page_number']), '--urls-file', 'page_urls_batch.json']
                )

                if not step3_success:
                    print(f"❌ Step 3 trang {batch_info['page_number']} thất bại")
                    break

                print(f"✅ Step 3 trang {batch_info['page_number']} hoàn thành")

                # Xóa batch file sau khi xử lý
                try:
                    if os.path.exists('page_urls_batch.json'):
                        os.remove('page_urls_batch.json')
                        print("🗑️ Đã xóa batch file đã xử lý")
                except:
                    pass

            # Chạy Step 2 để crawl trang tiếp theo
            print(f"\n📋 CHẠY STEP 2: Crawl trang {step2_status.get('current_page', 'unknown')}")
            step2_success = run_step_with_output(
                f"STEP 2: Crawl listings trang {step2_status.get('current_page', 'unknown')}",
                "step2_alonhadat_listings.py"
            )

            if not step2_success:
                print(f"❌ Step 2 trang {step2_status.get('current_page')} thất bại")
                break

            print(f"✅ Step 2 trang {step2_status.get('current_page')} hoàn thành")

            # Kiểm tra lại có batch mới không
            batch_info = check_batch_file()
            if not batch_info:
                print("⚠️ Step 2 hoàn thành nhưng không có batch URLs")
                continue

            # Chạy Step 3 cho batch mới
            print(f"\n🏡 CHẠY STEP 3: Xử lý batch trang {batch_info['page_number']}")
            step3_success = run_step_with_output(
                f"STEP 3: Crawl chi tiết trang {batch_info['page_number']}",
                "step3_alonhadat_details.py",
                ['--page', str(batch_info['page_number']), '--urls-file', 'page_urls_batch.json']
            )

            if not step3_success:
                print(f"❌ Step 3 trang {batch_info['page_number']} thất bại")
                break

            print(f"✅ Step 3 trang {batch_info['page_number']} hoàn thành")

            # Xóa batch file
            try:
                if os.path.exists('page_urls_batch.json'):
                    os.remove('page_urls_batch.json')
                    print("🗑️ Đã xóa batch file đã xử lý")
            except:
                pass

            # Nghỉ ngắn giữa các cycle
            print("⏸️ Nghỉ 3s trước cycle tiếp theo...")
            time.sleep(3)

    except KeyboardInterrupt:
        print("\n⏹️ Người dùng dừng workflow")
        return True

    print("\n" + "=" * 70)
    print("🏆 HOÀN THÀNH WORKFLOW!")
    print("=" * 70)
    print(f"🔄 Đã thực hiện {cycle_count} cycles")
    print("📊 Dữ liệu được lưu trong alonhadat_data.xlsx")

    # Hiển thị thống kê
    try:
        if os.path.exists('alonhadat_data.xlsx'):
            import pandas as pd
            df = pd.read_excel('alonhadat_data.xlsx', sheet_name='Properties')
            print(f"📈 Tổng cộng đã crawl: {len(df)} properties")
    except:
        pass

    return True


def main():
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                  🏠 ALO NHÀ ĐẤT CRAWLER 🏠                   ║
    ║                                                              ║
    ║           Công cụ crawl dữ liệu từ alonhadat.com.vn          ║
    ║                     SEQUENTIAL MODE v3.0                     ║
    ║                                                              ║
    ║  📌 Workflow:                                                ║
    ║     • Step 1: Tìm kiếm theo khu vực                          ║
    ║     • Loop: Step 2 crawl 1 trang → tự ngắt                  ║
    ║            → Main gọi Step 3 xử lý batch → tự ngắt          ║
    ║            → Main gọi Step 2 trang tiếp → lặp lại...         ║
    ║     • Dữ liệu được lưu real-time vào Excel                  ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)

    # Kiểm tra requirements
    print("🔍 Đang kiểm tra các thư viện cần thiết...")
    if not check_requirements():
        print("❌ Vui lòng cài đặt các thư viện cần thiết trước khi chạy.")
        return

    print("✅ Tất cả thư viện đã sẵn sàng!")

    while True:
        print(f"\n{'=' * 60}")
        print("🏠 ALO NHÀ ĐẤT CRAWLER - CHỌN CHỨC NĂNG")
        print(f"{'=' * 60}")
        print("1. 🚀 Chạy toàn bộ quy trình (Step 1 → Step 2 ↔ Step 3 Loop)")
        print("2. 🧹 Dọn dẹp files tạm")
        print("3. ❌ Thoát")
        print(f"{'=' * 60}")

        try:
            choice = input("👆 Chọn chức năng (1-3): ").strip()

            if choice == '1':
                # Chạy toàn bộ workflow
                print("🚀 TOÀN BỘ QUY TRÌNH SEQUENTIAL MODE")
                print("=" * 60)
                print("🎯 Bước 1: Tìm kiếm theo khu vực")
                print("🎯 Bước 2: Loop (Step2 crawl 1 trang → Step3 xử lý batch)")
                print("⏰ Thời gian: Có thể rất lâu tùy số trang")
                print("💾 Dữ liệu: Lưu real-time, có thể dừng giữa chừng")
                print("📊 Output: alonhadat_data.xlsx")
                print("🔄 Mỗi trang = 1 Step2 + 1 Step3 cycle")
                print("=" * 60)

                confirm = input("🤔 Bắt đầu toàn bộ quy trình? (y/n): ").lower()
                if confirm != 'y':
                    continue

                try:
                    success = run_full_workflow()

                    if success:
                        print("\n🎉 HOÀN THÀNH TOÀN BỘ QUY TRÌNH!")
                        print("📊 Dữ liệu đã được lưu vào alonhadat_data.xlsx")

                except KeyboardInterrupt:
                    print("\n⏹️ Người dùng dừng quy trình. Dữ liệu đã crawl vẫn được lưu.")

                input("\n⏸️ Nhấn Enter để tiếp tục...")

            elif choice == '2':
                # Dọn dẹp files tạm
                print("🧹 DỌNREP FILES TẠM")
                print("⚠️ Sẽ xóa các file config và progress, KHÔNG xóa dữ liệu Excel")
                confirm = input("🤔 Tiếp tục dọn dẹp? (y/n): ").lower()
                if confirm == 'y':
                    cleanup_temp_files()
                input("\n⏸️ Nhấn Enter để tiếp tục...")

            elif choice == '3':
                # Thoát
                print("👋 Cảm ơn bạn đã sử dụng Alo Nhà Đất Crawler!")
                break

            else:
                print("❌ Lựa chọn không hợp lệ. Vui lòng chọn từ 1-3.")

        except KeyboardInterrupt:
            print("\n\n⏹️ Người dùng dừng chương trình.")
            break
        except Exception as e:
            print(f"\n❌ Lỗi không mong muốn: {str(e)}")
            input("⏸️ Nhấn Enter để tiếp tục...")


if __name__ == "__main__":
    main()
