# step3_data_extractor.py
import re
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class AlonhadatDataExtractor:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def safe_find_element(self, selector, method=By.CSS_SELECTOR):
        """Tìm element an toàn, trả về None nếu không tìm thấy"""
        try:
            return self.driver.find_element(method, selector)
        except:
            return None

    def safe_find_elements(self, selector, method=By.CSS_SELECTOR):
        """Tìm elements an toàn, trả về list rỗng nếu không tìm thấy"""
        try:
            return self.driver.find_elements(method, selector)
        except:
            return []

    def clean_text(self, text):
        """Làm sạch text: loại bỏ khoảng trắng thừa, ký tự đặc biệt"""
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text.strip())

    def extract_number_from_text(self, text):
        """Trích xuất số từ text - FIX: xử lý tốt hơn các format số"""
        if not text:
            return None

        # Làm sạch text trước
        clean_text = re.sub(r'\s+', '', text)  # Loại bỏ tất cả khoảng trắng
        clean_text = clean_text.replace(',', '.')  # Chuyển dấu phẩy thành chấm

        # Tìm số (có thể có dấu chấm)
        match = re.search(r'\d+(?:\.\d+)?', clean_text)
        if match:
            try:
                return float(match.group())
            except:
                return None
        return None

    def parse_price(self, price_text):
        """Parse giá từ text như '29,85 tỷ' thành số - UPDATED: return None if contains 'triệu'"""
        if not price_text:
            return None, None

        price_text_lower = price_text.lower().strip()

        # NEW: Kiểm tra nếu chứa "triệu" thì return None để loại bỏ data
        if 'triệu' in price_text_lower or 'trieu' in price_text_lower:
            print(f"🚫 Loại bỏ data vì price chứa 'triệu': {price_text}")
            return None, None

        # Trích xuất số
        number = self.extract_number_from_text(price_text)
        if number is None:
            return None, None

        # Xác định đơn vị và chuyển đổi
        unit = ""
        if 'tỷ' in price_text_lower or 'ty' in price_text_lower:
            number = number * 1000000000  # tỷ
            unit = "tỷ"
        elif 'nghìn' in price_text_lower or 'ngàn' in price_text_lower or 'k' in price_text_lower.replace('km', ''):
            number = number * 1000  # nghìn
            unit = "nghìn"
        else:
            unit = "VND"

        return number, unit

    def parse_area(self, area_text):
        """Parse diện tích từ text như '60 m²' hoặc '60 m 2' thành số - FIXED"""
        if not area_text:
            return None

        # Làm sạch text: loại bỏ tất cả ký tự không phải số và dấu chấm/phẩy
        clean_text = re.sub(r'[^\d,\.]', '', area_text)

        # Tìm số trong text đã làm sạch
        number = self.extract_number_from_text(clean_text) // 10
        print(str(number) + "diện tích của data được trích xuất là")
        return number

    def calculate_price_per_m2(self, price_number, area_number):
        """
        Tính giá trên m² theo công thức mới: (price - (12 triệu x (floors x area)))/area
        - price_number: giá bán (VND)
        - area_number: diện tích (m²)
        - floors_number: số tầng (nếu có)
        """
        try:
            if not price_number or not area_number or area_number <= 0:
                return None

            result = round(price_number / area_number, 0)  # Làm tròn đến hàng đơn vị

            return result // 1000000

        except Exception as e:
            print(f"❌ Lỗi tính price_per_m2: {e}")
        return None

    def determine_level(self, house_type):
        """Xác định level dựa trên house_type - NEW FUNCTION"""
        if not house_type:
            return ""

        house_type_clean = house_type.strip()

        # Nếu house_type là "Nhà mặt tiền" thì level = 1, còn lại để trống
        if house_type_clean == "Nhà mặt tiền":
            return "1"
        else:
            return ""

    def clean_empty_values(self, value):
        """Làm sạch các giá trị rỗng như '--', '---', '_' thành chuỗi trống - NEW FUNCTION"""
        if not value:
            return ""

        value = value.strip()

        # Các pattern cần loại bỏ
        empty_patterns = ['---', '--', '-', '_']

        if value in empty_patterns:
            return ""

        return value

    def has_floors_info(self, floors_text):
        """
        Kiểm tra xem có thông tin số tầng hợp lệ không - NEW FUNCTION
        Returns True nếu có thông tin số tầng (cần loại bỏ data)
        Returns False nếu không có thông tin số tầng (giữ lại data)
        """
        if not floors_text:
            return False

        floors_text = floors_text.strip()

        # Các pattern coi như "không có thông tin"
        empty_patterns = ['---', '--', '-', '_', '']

        # Nếu là empty pattern thì coi như không có thông tin tầng
        if floors_text in empty_patterns:
            return False

        # Nếu có số hoặc chữ có nghĩa thì coi như có thông tin tầng
        # Tìm số trong text
        number_match = re.search(r'\d+', floors_text)
        if number_match:
            floors_number = int(number_match.group())
            # Nếu có số tầng > 0 thì return True để loại bỏ
            if floors_number > 0:
                print(f"🚫 Phát hiện có {floors_number} tầng - sẽ loại bỏ data: '{floors_text}'")
                return True

        # Kiểm tra các từ khóa chỉ số tầng
        floor_keywords = ['tầng', 'tang', 'lầu', 'lau', 'trệt', 'tret']
        floors_text_lower = floors_text.lower()

        for keyword in floor_keywords:
            if keyword in floors_text_lower:
                print(f"🚫 Phát hiện từ khóa tầng '{keyword}' - sẽ loại bỏ data: '{floors_text}'")
                return True

        return False

    def remove_location_prefix(self, location_text):
        """
        Loại bỏ tiền tố đường, phường, phố, xã... chỉ giữ tên gốc - NEW FUNCTION
        VD: "Phường Trung Hòa" → "Trung Hòa"
            "Đường Nguyễn Trãi" → "Nguyễn Trãi"
            "Phố Hàng Bài" → "Hàng Bài"
        """
        if not location_text:
            return ""

        location_text = location_text.strip()

        # Danh sách các tiền tố cần loại bỏ (không phân biệt hoa thường)
        prefixes = [
            'đường', 'duong',
            'phường', 'phuong',
            'phố', 'pho',
            'xã', 'xa',
            'quận', 'quan',
            'huyện', 'huyen',
            'thị trấn', 'thi tran',
            'thành phố', 'thanh pho',
            'tp', 'tp.',
            'tt', 'tt.'
        ]

        # Tạo pattern regex để match các tiền tố ở đầu chuỗi
        # Pattern: ^(prefix)\s+ (bắt đầu chuỗi, tiền tố, theo sau bởi khoảng trắng)
        for prefix in prefixes:
            pattern = r'^' + re.escape(prefix) + r'\s+'
            if re.match(pattern, location_text, re.IGNORECASE):
                # Loại bỏ tiền tố và khoảng trắng đầu
                cleaned = re.sub(pattern, '', location_text, flags=re.IGNORECASE).strip()
                print(f"🧹 Removed prefix '{prefix}' from '{location_text}' → '{cleaned}'")
                return cleaned

        # Nếu không match prefix nào, trả về nguyên bản
        return location_text

    def find_table_value_after_label(self, label_text):
        """Tìm giá trị trong bảng sau label cụ thể"""
        try:
            # Tìm tất cả các td trong moreinfor1
            tds = self.safe_find_elements('div.moreinfor1 td')

            for i, td in enumerate(tds):
                if label_text.lower() in td.text.lower():
                    # Lấy td tiếp theo
                    if i + 1 < len(tds):
                        return self.clean_text(tds[i + 1].text)

            return None
        except:
            return None

    def parse_date(self, date_text):
        """Parse ngày từ text theo định dạng dd/mm/yyyy"""
        if not date_text:
            return ""

        date_text = date_text.lower().strip()

        # Xử lý "hôm nay" và "hôm qua"
        if 'hôm nay' in date_text or 'today' in date_text:
            return datetime.now().strftime('%d/%m/%Y')
        elif 'hôm qua' in date_text or 'yesterday' in date_text:
            from datetime import timedelta
            yesterday = datetime.now() - timedelta(days=1)
            return yesterday.strftime('%d/%m/%Y')
        else:
            # Thử parse các format ngày khác và chuẩn hóa về dd/mm/yyyy
            date_patterns = [
                # DD/MM/YYYY hoặc DD-MM-YYYY
                r'(\d{1,2})[\/\-](\d{1,2})[\/\-](\d{4})',
                # YYYY/MM/DD hoặc YYYY-MM-DD
                r'(\d{4})[\/\-](\d{1,2})[\/\-](\d{1,2})',
                # DD/MM/YY
                r'(\d{1,2})[\/\-](\d{1,2})[\/\-](\d{2})$'
            ]

            for i, pattern in enumerate(date_patterns):
                match = re.search(pattern, date_text)
                if match:
                    try:
                        if i == 0:  # DD/MM/YYYY
                            day, month, year = match.groups()
                        elif i == 1:  # YYYY/MM/DD
                            year, month, day = match.groups()
                        elif i == 2:  # DD/MM/YY
                            day, month, year_short = match.groups()
                            # Chuyển YY thành YYYY (giả sử 00-30 là 20xx, 31-99 là 19xx)
                            year_int = int(year_short)
                            year = str(2000 + year_int) if year_int <= 30 else str(1900 + year_int)

                        # Validate ngày tháng hợp lệ
                        day_int, month_int, year_int = int(day), int(month), int(year)
                        if 1 <= day_int <= 31 and 1 <= month_int <= 12 and 1900 <= year_int <= 2100:
                            return f"{day_int:02d}/{month_int:02d}/{year_int}"
                    except (ValueError, TypeError):
                        continue

            # Nếu không parse được, trả về text gốc
            return date_text

    def parse_location(self, location_text):
        """
        Parse địa chỉ thành các thành phần riêng biệt - UPDATED: remove prefixes
        Input: "Phố Trung Kính, Phường Trung Hòa, Quận Cầu Giấy, Hà Nội"

        Lưu 3 phần tử đầu vào street, ward, district và loại bỏ Hà Nội
        LOẠI BỎ các tiền tố "Phố", "Đường", "Phường", "Quận"

        Returns: dict with keys: house_number, street, ward, district
        """
        if not location_text:
            return {
                'house_number': '',
                'street': '',
                'ward': '',
                'district': ''
            }

        # Làm sạch text đầu vào
        location_text = self.clean_text(location_text)

        # Khởi tạo kết quả
        result = {
            'house_number': '',
            'street': '',
            'ward': '',
            'district': ''
        }

        # Tách các phần bằng dấu phẩy
        parts = [part.strip() for part in location_text.split(',')]

        # Loại bỏ "Hà Nội" (không phân biệt hoa thường)
        parts = [p for p in parts if p.lower() != 'hà nội']

        # Xử lý theo thứ tự: street (phần tử 1), ward (phần tử 2), district (phần tử 3)
        if len(parts) >= 1:
            street_part = parts[0].strip()

            # Kiểm tra xem có số nhà ở đầu không
            # Pattern: số (có thể có chữ cái) ở đầu chuỗi
            house_number_pattern = r'^(\d+[a-zA-Z]?(?:/\d+[a-zA-Z]?)*)\s+'
            house_match = re.match(house_number_pattern, street_part)

            if house_match:
                # Có số nhà
                result['house_number'] = house_match.group(1)
                # Phần còn lại là street - LOẠI BỎ tiền tố
                street_remaining = street_part[house_match.end():].strip()
                result['street'] = self.remove_location_prefix(street_remaining)
            else:
                # Không có số nhà, toàn bộ là street - LOẠI BỎ tiền tố
                result['house_number'] = ''
                result['street'] = self.remove_location_prefix(street_part)

        # Ward (phần tử thứ 2) - LOẠI BỎ tiền tố "Phường"
        if len(parts) >= 2:
            result['ward'] = self.remove_location_prefix(parts[1].strip())

        # District (phần tử thứ 3) - LOẠI BỎ tiền tố "Quận"
        if len(parts) >= 3:
            result['district'] = self.remove_location_prefix(parts[2].strip())

        # Debug info
        print(f"🏠 Location parsing (UPDATED - Remove Prefixes):")
        print(f"   Input: {location_text}")
        print(f"   Parts after removing 'Hà Nội': {parts}")
        print(f"   → house_number: '{result['house_number']}'")
        print(f"   → street: '{result['street']}'")
        print(f"   → ward: '{result['ward']}'")
        print(f"   → district: '{result['district']}'")

        return result

    def extract_property_data(self, detail_url):
        """Trích xuất dữ liệu theo cấu trúc cột mới - UPDATED: Skip data with floors info"""

        # Sử dụng OrderedDict để đảm bảo thứ tự cột
        from collections import OrderedDict

        property_data = OrderedDict([
            ('links', detail_url),  # Cột 1
            ('title', ''),  # Cột 2
            ('price', ''),  # Cột 3
            ('area', ''),  # Cột 4
            ('price_per_m2', ''),  # Cột 5
            ('house_direction', ''),  # Cột 6
            ('house_type', ''),  # Cột 7
            ('frontage', ''),  # Cột 8
            ('way_in', ''),  # Cột 9
            ('bedroom', ''),  # Cột 10
            ('toilet', ''),  # Cột 11
            ('floors', ''),  # Cột 12
            ('level', ''),  # Cột 13 - NEW
            ('house_number', ''),  # Cột 14
            ('street', ''),  # Cột 15
            ('ward', ''),  # Cột 16
            ('district', ''),  # Cột 17
            ('property_legal_document', ''),  # Cột 18
            ('date_submitted', ''),  # Cột 19
            ('phone', ''),  # Cột 20
            ('description', '')  # Cột 21
        ])

        try:
            # 1. LINKS đã được set ở trên (cột 1)

            # 2. TITLE (cột 2)
            title_elem = self.safe_find_element('div.property div.title h1')
            property_data['title'] = self.clean_text(title_elem.text) if title_elem else ""

            # 3. PRICE (cột 3) - UPDATED: Check for 'triệu'
            price_elem = self.safe_find_element('div.moreinfor span.price span.value')
            price_text = price_elem.text if price_elem else ""
            price_number, price_unit = self.parse_price(price_text)

            # NEW: Nếu price chứa 'triệu', return None để loại bỏ data này
            if price_number is None and price_unit is None and 'triệu' in price_text.lower():
                print(f"🚫 SKIPPING data vì price chứa 'triệu': {price_text}")
                return None

            property_data['price'] = self.clean_text(price_text)

            # 4. AREA (cột 4)
            area_elem = self.safe_find_element('div.moreinfor span.square span.value')
            area_text = area_elem.text if area_elem else ""
            area_number = self.parse_area(area_text)
            property_data['area'] = self.clean_text(area_text)

            # 12. FLOORS - UPDATED: Kiểm tra floors để loại bỏ data nếu có thông tin tầng (cột 12)
            floors_raw = self.find_table_value_after_label("Số lầu") or ""

            # NEW: Kiểm tra nếu có thông tin số tầng thì loại bỏ data
            if self.has_floors_info(floors_raw):
                print(f"🚫 SKIPPING data vì có thông tin số tầng: '{floors_raw}'")
                return None

            property_data['floors'] = self.clean_empty_values(floors_raw)

            # 6. HOUSE_DIRECTION - UPDATED: Clean "_" to empty (cột 6)
            house_direction_raw = self.find_table_value_after_label("Hướng") or ""
            property_data['house_direction'] = self.clean_empty_values(house_direction_raw)

            # 7. HOUSE_TYPE (cột 7)
            property_data['house_type'] = self.find_table_value_after_label("Loại BDS") or ""

            # 8-11. UPDATED: Clean "---" values to empty (cột 8-11)
            frontage_raw = self.find_table_value_after_label("Chiều ngang") or ""
            property_data['frontage'] = self.clean_empty_values(frontage_raw)

            way_in_raw = self.find_table_value_after_label("Đường trước nhà") or ""
            property_data['way_in'] = self.clean_empty_values(way_in_raw)

            bedroom_raw = self.find_table_value_after_label("Số phòng ngủ") or ""
            property_data['bedroom'] = self.clean_empty_values(bedroom_raw)

            toilet_raw = self.find_table_value_after_label("Số toilet") or ""
            property_data['toilet'] = self.clean_empty_values(toilet_raw)

            # 5. PRICE_PER_M2 (tự tính với công thức mới) - UPDATED (cột 5)
            # Sử dụng floors đã được validate
            price_per_m2 = self.calculate_price_per_m2(price_number, area_number)
            if price_per_m2:
                property_data['price_per_m2'] = f"{price_per_m2:,.0f}"
            else:
                property_data['price_per_m2'] = ""

            # 13. LEVEL - NEW LOGIC (cột 13)
            property_data['level'] = self.determine_level(property_data['house_type'])

            # 14-17. LOCATION PARSING - UPDATED: Remove prefixes (cột 14-17)
            location_elem = self.safe_find_element('div.address span.value')
            location_text = self.clean_text(location_elem.text) if location_elem else ""

            # Parse location thành các thành phần riêng biệt - với removal của prefixes
            location_parts = self.parse_location(location_text)
            property_data['house_number'] = location_parts['house_number']
            property_data['street'] = location_parts['street']
            property_data['ward'] = location_parts['ward']
            property_data['district'] = location_parts['district']

            # 18. PROPERTY_LEGAL_DOCUMENT (cột 18)
            property_data['property_legal_document'] = self.find_table_value_after_label("Pháp lý") or ""

            # 19. DATE_SUBMITTED (cột 19)
            date_elem = self.safe_find_element('div.property div.title span.date')
            date_text = date_elem.text if date_elem else ""
            property_data['date_submitted'] = self.parse_date(date_text)

            # 20. PHONE (cột 20)
            phone_elem = self.safe_find_element('div.contact-info div.fone a[href^="tel:"]')
            if phone_elem:
                phone_href = phone_elem.get_attribute('href')
                # Trích xuất số từ href="tel:0977961237"
                phone_match = re.search(r'tel:([0-9\.]+)', phone_href)
                if phone_match:
                    property_data['phone'] = phone_match.group(1)
                else:
                    property_data['phone'] = self.clean_text(phone_elem.text)
            else:
                property_data['phone'] = ""

            # 21. DESCRIPTION (cột 21)
            desc_elem = self.safe_find_element('div.detail.text-content')
            property_data['description'] = self.clean_text(desc_elem.text) if desc_elem else ""

            return property_data

        except Exception as e:
            print(f"❌ Lỗi trích xuất dữ liệu từ {detail_url}: {e}")
            return None

    def get_column_order(self):
        """Trả về thứ tự cột cho file Excel - Updated with Level column"""
        return [
            'links',  # Cột 1
            'title',  # Cột 2
            'price',  # Cột 3
            'area',  # Cột 4
            'price_per_m2',  # Cột 5
            'house_direction',  # Cột 6
            'house_type',  # Cột 7
            'frontage',  # Cột 8
            'way_in',  # Cột 9
            'bedroom',  # Cột 10
            'toilet',  # Cột 11
            'floors',  # Cột 12
            'level',  # Cột 13 - NEW
            'house_number',  # Cột 14
            'street',  # Cột 15
            'ward',  # Cột 16
            'district',  # Cột 17
            'property_legal_document',  # Cột 18
            'date_submitted',  # Cột 19
            'phone',  # Cột 20
            'description'  # Cột 21
        ]

    def validate_extracted_data(self, data):
        """Validate dữ liệu đã trích xuất"""
        if not data:
            return False

        # Kiểm tra các trường bắt buộc
        required_fields = ['title', 'links']
        for field in required_fields:
            if not data.get(field):
                print(f"⚠️ Thiếu trường bắt buộc: {field}")
                return False

        return True

    def print_extracted_data(self, data):
        """In dữ liệu đã trích xuất để debug"""
        if not data:
            print("❌ Không có dữ liệu")
            return

        print(f"📋 Dữ liệu trích xuất:")
        for key, value in data.items():
            value_str = str(value)[:100] + "..." if len(str(value)) > 100 else str(value)
            print(f"   {key:25}: {value_str}")


# Test function với mẫu dữ liệu thực tế - UPDATED with floors filtering test
def test_extractor_with_sample():
    """Test function với dữ liệu mẫu - UPDATED: Test floors detection and filtering"""

    print("🧪 Test AlonhadatDataExtractor với dữ liệu mẫu (UPDATED - Skip data with floors):")
    print("-" * 80)

    # Tạo mock extractor để test các function riêng lẻ
    class MockExtractor(AlonhadatDataExtractor):
        def __init__(self):
            pass  # Không cần driver cho test

    extractor = MockExtractor()

    # Test has_floors_info - NEW TEST
    print("1. Test has_floors_info (NEW):")
    test_floors = [
        "3",  # Có số tầng -> True
        "4 tầng",  # Có từ khóa tầng -> True
        "2 lầu",  # Có từ khóa lầu -> True
        "1 trệt",  # Có từ khóa trệt -> True
        "---",  # Empty pattern -> False
        "--",  # Empty pattern -> False
        "_",  # Empty pattern -> False
        "",  # Empty -> False
        None,  # None -> False
        "5 Tang",  # Có từ khóa (tiếng việt không dấu) -> True
        "Nhà 2 tầng",  # Có cả số và từ khóa -> True
        "0",  # Số = 0 -> False
        "Không có"  # Text khác -> False
    ]

    for floors_text in test_floors:
        has_floors = extractor.has_floors_info(floors_text)
        action = "🚫 SKIP" if has_floors else "✅ KEEP"
        print(f"   '{floors_text}' → {has_floors} ({action})")
    print()

    # Test clean_empty_values - EXISTING TEST
    print("2. Test clean_empty_values:")
    test_empty_values = ["---", "--", "-", "_", "   ---   ", "Đông", "", None, "5m"]
    for value in test_empty_values:
        cleaned = extractor.clean_empty_values(value)
        print(f"   '{value}' → '{cleaned}'")
    print()

    # Test remove_location_prefix - EXISTING TEST
    print("3. Test remove_location_prefix:")
    test_locations = [
        "Phường Trung Hòa",
        "Đường Nguyễn Trãi",
        "Phố Hàng Bài",
        "Quận Hoàng Mai",
        "Xã Đại Mỗ",
        "TP Hà Nội",
        "Tt. Sóc Sơn",
        "Nguyễn Du",  # Không có tiền tố
        "123 Lê Lợi"  # Có số nhà
    ]

    for location in test_locations:
        cleaned = extractor.remove_location_prefix(location)
        print(f"   '{location}' → '{cleaned}'")
    print()

    # Test parse_price with 'triệu' filtering - EXISTING TEST
    print("4. Test parse_price (with triệu filtering):")
    test_prices = [
        "29,85 tỷ",  # OK
        "15 triệu",  # Should be filtered out
        "325 triệu",  # Should be filtered out
        "2.5 tỷ",  # OK
        "500 nghìn",  # OK
        "800 Triệu"  # Should be filtered out (case insensitive)
    ]

    for price_text in test_prices:
        number, unit = extractor.parse_price(price_text)
        if number is None and unit is None:
            print(f"   '{price_text}' → FILTERED OUT (contains triệu)")
        else:
            print(f"   '{price_text}' → {number:,.0f} ({unit})")
    print()

    # Test parse_location with prefix removal - EXISTING TEST
    print("5. Test parse_location (with prefix removal):")
    test_locations = [
        "Đường Vĩnh Hưng, Phường Vĩnh Hưng, Quận Hoàng Mai, Hà Nội",
        "123 Phố Láng, Phường Thành Công, Quận Ba Đình, Hà Nội",
        "45A/7 Nguyễn Trãi, Phường Bến Thành, Quận 1, TP HCM",
        "Phố Hàng Bài, Phường Hàng Bài, Quận Hoàn Kiếm, Hà Nội"
    ]

    for location_text in test_locations:
        print(f"\n   Test: '{location_text}'")
        result = extractor.parse_location(location_text)
        print(f"   → house_number: '{result['house_number']}'")
        print(f"   → street: '{result['street']}'")
        print(f"   → ward: '{result['ward']}'")
        print(f"   → district: '{result['district']}'")

    # Test calculate_price_per_m2 with new formula - EXISTING TEST
    print("\n6. Test calculate_price_per_m2 (NEW FORMULA):")
    test_cases = [
        ("29,85 tỷ", "60 m²", "3"),  # Giá cao, có tầng
        ("15 tỷ", "100 m²", "4"),  # Giá trung bình, nhiều tầng
        ("5 tỷ", "50 m²", "2"),  # Giá thấp, ít tầng
        ("10 tỷ", "80 m²", ""),  # Không có thông tin tầng
        ("3 tỷ", "40 m²", "5")  # Giá thấp, nhiều tầng (có thể âm)
    ]

    for price_text, area_text, floors_text in test_cases:
        price_number, _ = extractor.parse_price(price_text)
        area_number = extractor.parse_area(area_text)
        floors_cleaned = extractor.clean_empty_values(floors_text)
        price_per_m2 = extractor.calculate_price_per_m2(price_number, area_number)

        print(f"\n   📊 Test case:")
        print(f"   Giá: {price_text} ({price_number:,.0f} VND)" if price_number else f"   Giá: {price_text} (None)")
        print(f"   Diện tích: {area_text} ({area_number} m²)" if area_number else f"   Diện tích: {area_text} (None)")
        print(f"   Số tầng: '{floors_text}' → '{floors_cleaned}'")
        print(f"   → Price/m²: {price_per_m2:,.0f} VND/m²" if price_per_m2 else "   → Price/m²: None")
        print("   " + "-" * 50)

    # Test parse_date
    print("\n7. Test parse_date:")
    test_dates = ["Hôm nay", "8/12/2025", "15-01-2024", "hôm qua", "2025/12/08", "25/12/99", "01/01/2025"]
    for date_text in test_dates:
        parsed_date = extractor.parse_date(date_text)
        print(f"   '{date_text}' → {parsed_date}")

    # Test simulate extract_property_data filtering scenarios - UPDATED
    print("\n8. Test extract_property_data filtering scenarios (UPDATED - with floors detection):")
    print("   📝 Scenarios that would be SKIPPED:")

    test_scenarios = [
        {
            "name": "Price với 'triệu'",
            "price": "15 triệu",
            "floors": "---",
            "expected": "SKIP - price contains 'triệu'"
        },
        {
            "name": "Có số tầng (số)",
            "price": "10 tỷ",
            "floors": "3",
            "expected": "SKIP - has floors info"
        },
        {
            "name": "Có số tầng (từ khóa)",
            "price": "8 tỷ",
            "floors": "2 tầng",
            "expected": "SKIP - has floors info"
        },
        {
            "name": "Có số lầu",
            "price": "12 tỷ",
            "floors": "4 lầu",
            "expected": "SKIP - has floors info"
        },
        {
            "name": "Có trệt",
            "price": "6 tỷ",
            "floors": "1 trệt",
            "expected": "SKIP - has floors info"
        },
        {
            "name": "Floors rỗng (---)",
            "price": "5 tỷ",
            "floors": "---",
            "expected": "KEEP - no floors info"
        },
        {
            "name": "Floors rỗng (_)",
            "price": "7 tỷ",
            "floors": "_",
            "expected": "KEEP - no floors info"
        },
        {
            "name": "Floors empty",
            "price": "9 tỷ",
            "floors": "",
            "expected": "KEEP - no floors info"
        },
        {
            "name": "Valid data - no floors",
            "price": "12 tỷ",
            "floors": "--",
            "expected": "KEEP - valid data"
        }
    ]

    for scenario in test_scenarios:
        print(f"\n   🔍 {scenario['name']}:")
        print(f"      Price: {scenario['price']}")
        print(f"      Floors: {scenario['floors']}")

        # Test price filtering
        price_number, price_unit = extractor.parse_price(scenario['price'])
        price_skip = price_number is None and price_unit is None and 'triệu' in scenario['price'].lower()

        # Test floors filtering
        floors_skip = extractor.has_floors_info(scenario['floors'])

        if price_skip:
            result = "🚫 SKIP - price contains 'triệu'"
        elif floors_skip:
            result = "🚫 SKIP - has floors info"
        else:
            result = "✅ KEEP - valid data"

        print(f"      → {result}")
        print(f"      Expected: {scenario['expected']}")

    print("\n" + "=" * 80)
    print("✅ Test hoàn thành!")
    print("💡 Các tính năng mới:")
    print("   🚫 Lọc bỏ data có price chứa 'triệu'")
    print("   🚫 Lọc bỏ data có thông tin số tầng (NEW)")
    print("   🧹 Làm sạch '_' trong house_direction")
    print("   🧹 Làm sạch '---' trong frontage, way_in, bedroom, toilet, floors")
    print("   🏷️  Loại bỏ tiền tố đường/phường/phố/quận... trong địa chỉ")
    print("   🧮 Công thức tính price_per_m2 mới: price/area")
    print("\n🔧 Logic mới trong extract_property_data:")
    print("   1. Kiểm tra price có chứa 'triệu' → return None")
    print("   2. Kiểm tra floors có thông tin số tầng → return None (NEW)")
    print("   3. Chỉ xử lý data không có thông tin tầng")
    print("\n📋 Floors detection patterns:")
    print("   • Số > 0: '3', '4', '5'")
    print("   • Từ khóa: 'tầng', 'lầu', 'trệt', 'tang'")
    print("   • Kết hợp: '2 tầng', '3 lầu', 'Nhà 4 tầng'")
    print("   • Ignore: '---', '--', '_', '', '0', 'Không có'")


if __name__ == "__main__":
    test_extractor_with_sample()