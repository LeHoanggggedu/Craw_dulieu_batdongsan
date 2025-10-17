# CÀI ĐẶT CHO GOOGLE COLAB
# Chạy các cell này trước khi chạy code chính

# Cell 1: Cài đặt thư viện cần thiết
#!pip install openpyxl

# Cell 2: Cài đặt font tiếng Việt
#!apt-get update -qq
#!apt-get install -y fonts-dejavu-core fontconfig
#!fc-cache -fv

# Cell 3: Import và cấu hình
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.patches import Patch
from matplotlib import font_manager
import warnings
import os
import glob

# Cấu hình matplotlib cho tiếng Việt
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False
warnings.filterwarnings('ignore')

# Cấu hình hiển thị đầy đủ - QUAN TRỌNG cho hiển thị tất cả dữ liệu
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)  # Hiển thị TẤT CẢ dòng
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)

print("✅ Đã cài đặt và cấu hình thành công cho Google Colab!")


class StreetLevelScatterAnalyzer:
    def __init__(self):
        """
        Khởi tạo analyzer chuyên phân tích theo đường phố và level
        """
        self.df = None
        self.df_cleaned = None
        self.level_data = {}
        self.level_names = {
            1: "Loại 1 - Nhà cấp 1",
            2: "Loại 2 - Nhà cấp 2",
            3: "Loại 3 - Nhà cấp 3",
            4: "Loại 4 - Nhà cấp 4"
        }

    def list_files_in_colab(self):
        """
        Liệt kê tất cả file có sẵn trong thư mục Colab
        """
        print("📁 DANH SÁCH FILE TRONG GOOGLE COLAB:")
        print("="*50)

        # Tìm file Excel và CSV
        excel_files = glob.glob("*.xlsx") + glob.glob("*.xls")
        csv_files = glob.glob("*.csv")

        all_files = []

        if excel_files:
            print("📊 FILE EXCEL:")
            for i, file in enumerate(excel_files, 1):
                print(f"   {i}. {file}")
                all_files.append(file)

        if csv_files:
            print("\n📋 FILE CSV:")
            start_idx = len(excel_files) + 1
            for i, file in enumerate(csv_files, start_idx):
                print(f"   {i}. {file}")
                all_files.append(file)

        if not all_files:
            print("❌ Không tìm thấy file Excel hoặc CSV nào!")
            print("💡 Hãy upload file vào Colab trước khi chạy phân tích")
            return None

        return all_files

    def select_and_load_file(self):
        """
        Cho phép người dùng chọn file và tự động load
        """
        files = self.list_files_in_colab()
        if not files:
            return False

        print(f"\n🎯 CHỌN FILE ĐỂ PHÂN TÍCH:")
        print("Nhập số thứ tự của file bạn muốn phân tích:")

        try:
            choice = int(input("Nhập số: ")) - 1
            if 0 <= choice < len(files):
                selected_file = files[choice]
                print(f"✅ Đã chọn file: {selected_file}")
                return self.load_data(selected_file)
            else:
                print("❌ Số không hợp lệ!")
                return False
        except (ValueError, KeyboardInterrupt):
            print("❌ Đầu vào không hợp lệ!")
            return False

    def load_data(self, file_path):
        """
        Đọc dữ liệu từ file
        """
        try:
            print(f"📖 Đang đọc file: {file_path}")

            if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                self.df = pd.read_excel(file_path)
            else:
                # Thử các encoding khác nhau cho CSV
                encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
                for encoding in encodings:
                    try:
                        self.df = pd.read_csv(file_path, encoding=encoding)
                        print(f"✅ Đọc thành công với encoding: {encoding}")
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    print("❌ Không thể đọc file với các encoding thông thường")
                    return False

            print(f"📊 Đọc được {len(self.df)} dòng dữ liệu")
            return True

        except Exception as e:
            print(f"❌ Lỗi khi đọc file: {e}")
            return False

    def clean_and_prepare_data(self):
        """
        Làm sạch và chuẩn bị dữ liệu - chỉ in thống kê cần thiết
        """
        if self.df is None:
            return False

        # Xóa khoảng trắng trong tên cột
        self.df.columns = self.df.columns.str.strip()

        # Tìm các cột cần thiết
        required_cols = {
            'level': None,
            'price_per_m2': None,
            'street': None,
            'district': None
        }

        # Tìm cột level
        for col in self.df.columns:
            if 'level' in col.lower():
                required_cols['level'] = col
                break

        # Tìm cột price_per_m2
        for col in self.df.columns:
            if 'price_per_m2' in col.lower():
                required_cols['price_per_m2'] = col
                break

        # Tìm cột street
        for col in self.df.columns:
            if 'street' in col.lower() or 'duong' in col.lower():
                required_cols['street'] = col
                break

        # Tìm cột district
        for col in self.df.columns:
            if 'district' in col.lower() or 'quan' in col.lower():
                required_cols['district'] = col
                break

        # Kiểm tra các cột bắt buộc
        missing_cols = [k for k, v in required_cols.items() if v is None]
        if missing_cols:
            print(f"❌ Không tìm thấy các cột: {missing_cols}")
            return False

        # Sao chép dữ liệu để xử lý
        df_work = self.df.copy()

        # Chuẩn hóa tên cột
        df_work = df_work.rename(columns={
            required_cols['level']: 'level',
            required_cols['price_per_m2']: 'price_per_m2',
            required_cols['street']: 'street',
            required_cols['district']: 'district'
        })

        # Chuyển đổi kiểu dữ liệu
        df_work["price_per_m2"] = pd.to_numeric(df_work["price_per_m2"], errors="coerce")
        df_work["level"] = pd.to_numeric(df_work["level"], errors="coerce")
        df_work["street"] = df_work["street"].fillna("").astype(str)
        df_work["district"] = df_work["district"].fillna("").astype(str)

        # Loại bỏ dữ liệu không hợp lệ
        initial_count = len(df_work)
        df_work = df_work.dropna(subset=['level', 'price_per_m2', 'street', 'district'])
        valid_count = len(df_work)
        print(f"📊 Dữ liệu hợp lệ: {valid_count}/{initial_count} dòng")

        # Lọc outlier theo IQR
        Q1 = df_work['price_per_m2'].quantile(0.25)
        Q3 = df_work['price_per_m2'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR

        df_work = df_work[(df_work['price_per_m2'] >= lower_bound) & (df_work['price_per_m2'] <= upper_bound)]
        final_count = len(df_work)
        outlier_removed = valid_count - final_count
        print(f"🧹 Loại bỏ {outlier_removed} outliers, còn {final_count} dòng để phân tích")

        # Tạo cột street_full
        df_work['street_full'] = df_work['street'] + " - " + df_work['district']

        # Lưu dữ liệu đã làm sạch
        self.df_cleaned = df_work
        return True

    def analyze_by_level(self):
        """
        Phân tích dữ liệu theo từng level - chỉ in thông tin cần thiết
        """
        if self.df_cleaned is None:
            return False

        # Lấy các level có trong dữ liệu
        available_levels = sorted([int(x) for x in self.df_cleaned['level'].dropna().unique()])
        print(f"🏠 Levels trong dữ liệu: {available_levels}")

        self.level_data = {}

        for level in available_levels:
            # Lọc dữ liệu theo level
            level_df = self.df_cleaned[self.df_cleaned['level'] == level].copy()

            if len(level_df) == 0:
                continue

            # Tính thống kê theo đường - GIỮ TẤT CẢ ĐƯỜNG
            street_stats = level_df.groupby('street_full').agg({
                'price_per_m2': ['count', 'mean', 'median', 'min', 'max', 'std'],
                'street': 'first',
                'district': 'first'
            }).round(2)

            # Làm phẳng tên cột
            street_stats.columns = [
                'so_luong_bds', 'gia_m2_tb', 'gia_m2_median',
                'gia_m2_min', 'gia_m2_max', 'gia_m2_std',
                'ten_duong', 'ten_quan'
            ]

            # Sắp xếp theo giá trung bình giảm dần
            street_stats = street_stats.sort_values('gia_m2_tb', ascending=False)

            # Tính average price per street cho vẽ đường xu hướng
            avg_price_per_street = level_df.groupby('street_full')['price_per_m2'].mean().reset_index()
            avg_price_per_street = avg_price_per_street.sort_values('price_per_m2', ascending=True)

            # Đổi tên cột để hiển thị đẹp hơn
            level_df_display = level_df.rename(columns={"price_per_m2": "price_per_m2 (triệu/m2)"})
            avg_price_per_street = avg_price_per_street.rename(columns={"price_per_m2": "price_per_m2 (triệu/m2)"})

            # Tạo categorical để sắp xếp đúng thứ tự trên biểu đồ
            level_df_display['street_full'] = pd.Categorical(
                level_df_display['street_full'],
                categories=avg_price_per_street['street_full'],
                ordered=True
            )

            self.level_data[level] = {
                'stats': street_stats,
                'raw_data': level_df,
                'display_data': level_df_display,
                'avg_price_data': avg_price_per_street
            }

        return True

    def show_all_summary_tables(self):
        """
        Hiển thị bảng tổng kết đầy đủ cho tất cả level - ĐẢM BẢO HIỂN THỊ TẤT CẢ DÒNG
        """
        print("\n" + "="*100)
        print("📊 BẢNG TỔNG KẾT ĐẦY ĐỦ THEO LEVEL VÀ ĐƯỜNG PHỐ")
        print("="*100)

        for level in sorted(self.level_data.keys()):
            level_name = self.level_names.get(level, f'Level {level}')
            street_stats = self.level_data[level]['stats']

            print(f"\n🏠 {level_name.upper()}")
            print("-" * 80)
            print(f"📈 Tổng số đường: {len(street_stats)} | Tổng số BDS: {street_stats['so_luong_bds'].sum()}")

            # ĐẢM BẢO HIỂN THỊ TẤT CẢ DÒNG - sử dụng context manager
            with pd.option_context('display.max_rows', None):
                print(street_stats.to_string())

            print("\n" + "-" * 80)
            if level_name == "Loại 1 - Nhà cấp 1":
                for index,row in street_stats.iterrows():
                    print('Đường:'+str(row['ten_duong'])+'-'+str(row['ten_quan']),',Giá Trung Bình:'+str(row['gia_m2_tb']))

    def create_scatter_plot_for_level(self, level):
        """
        Tạo biểu đồ phân tán cho một level - tối ưu hóa hiển thị
        """
        if level not in self.level_data:
            return

        level_info = self.level_data[level]
        street_stats = level_info['stats']
        display_data = level_info['display_data']
        avg_price_data = level_info['avg_price_data']

        # Lấy danh sách đường theo thứ tự
        unique_streets = avg_price_data['street_full']
        num_streets = len(unique_streets)

        # Tự động điều chỉnh kích thước figure
        if num_streets <= 10:
            figsize = (16, 10)
        elif num_streets <= 20:
            figsize = (20, 12)
        elif num_streets <= 40:
            figsize = (28, 14)
        elif num_streets <= 60:
            figsize = (36, 16)
        else:
            figsize = (45, 18)

        plt.figure(figsize=figsize)

        # Tạo color palette mở rộng
        if len(unique_streets) <= 20:
            palette = sns.color_palette('tab20', n_colors=len(unique_streets))
        elif len(unique_streets) <= 40:
            palette = sns.color_palette('tab20', n_colors=20) + sns.color_palette('Set3', n_colors=len(unique_streets)-20)
        else:
            palette = (sns.color_palette('tab20', n_colors=20) +
                      sns.color_palette('Set3', n_colors=12) +
                      sns.color_palette('husl', n_colors=len(unique_streets)-32))

        color_map = dict(zip(unique_streets, palette))

        # Scatter plot giá từng BDS
        sns.scatterplot(
            x='street_full',
            y='price_per_m2 (triệu/m2)',
            data=display_data,
            hue='street_full',
            palette=color_map,
            alpha=0.6,
            s=80,
            legend=False
        )

        # Vẽ đường giá trung bình
        plt.plot(
            avg_price_data['street_full'],
            avg_price_data['price_per_m2 (triệu/m2)'],
            color='red',
            linewidth=4,
            marker='o',
            markersize=8,
            label='Đường xu hướng giá TB',
            alpha=0.9
        )

        # Thiết lập trục X
        if num_streets <= 15:
            rotation_angle = 45
            ha_setting = 'right'
            fontsize = 10
        elif num_streets <= 30:
            rotation_angle = 60
            ha_setting = 'right'
            fontsize = 9
        elif num_streets <= 50:
            rotation_angle = 75
            ha_setting = 'right'
            fontsize = 8
        else:
            rotation_angle = 90
            ha_setting = 'center'
            fontsize = 7

        # Rút gọn tên đường nếu có quá nhiều
        if num_streets > 30:
            street_labels = []
            for street in unique_streets:
                if len(street) > 25:
                    parts = street.split(' - ')
                    if len(parts) == 2:
                        street_short = parts[0][:15] + '...' if len(parts[0]) > 15 else parts[0]
                        district_short = parts[1][:8] + '...' if len(parts[1]) > 8 else parts[1]
                        street_labels.append(f"{street_short} - {district_short}")
                    else:
                        street_labels.append(street[:22] + '...')
                else:
                    street_labels.append(street)
        else:
            street_labels = unique_streets

        plt.xticks(
            ticks=range(len(unique_streets)),
            labels=street_labels,
            rotation=rotation_angle,
            ha=ha_setting,
            fontsize=fontsize
        )

        # Labels và title
        level_name = self.level_names.get(level, f'Level {level}')
        plt.xlabel("Đường - Quận", fontsize=14, fontweight='bold')
        plt.ylabel("Giá m² (triệu VNĐ)", fontsize=14, fontweight='bold')
        plt.title(f'PHÂN TÍCH GIÁ {level_name.upper()} THEO ĐƯỜNG PHỐ - HÀ NỘI\n'
                 f'📊 {len(unique_streets)} đường | '
                 f'🏠 {len(display_data)} BDS | '
                 f'💰 TB: {display_data["price_per_m2 (triệu/m2)"].mean():.1f} tr/m²',
                 fontsize=16, fontweight='bold', pad=20)

        plt.grid(True, linestyle='--', alpha=0.5)

        # Highlight top streets nếu không quá đông
        if num_streets <= 50:
            num_highlight = max(3, min(10, int(len(avg_price_data) * 0.05)))
            top_streets = avg_price_data.tail(num_highlight)

            for i, (idx, row) in enumerate(top_streets.iterrows()):
                street_name = row['street_full']
                price = row['price_per_m2 (triệu/m2)']
                x_pos = list(unique_streets).index(street_name)

                if len(street_name) <= 25:
                    display_name = street_name
                else:
                    parts = street_name.split(' - ')
                    if len(parts) == 2:
                        street_short = parts[0][:12] + '..' if len(parts[0]) > 12 else parts[0]
                        district_short = parts[1]
                        display_name = f"{street_short} - {district_short}"
                    else:
                        display_name = street_name[:22] + '..'

                plt.annotate(f'TOP {num_highlight-i}\n{display_name}\n{price:.1f} tr/m²',
                            xy=(x_pos, price),
                            xytext=(x_pos, price + avg_price_data['price_per_m2 (triệu/m2)'].max() * 0.12),
                            ha='center', va='bottom',
                            fontsize=8, fontweight='bold',
                            bbox=dict(boxstyle="round,pad=0.3",
                                    facecolor="yellow",
                                    alpha=0.8,
                                    edgecolor='orange'),
                            arrowprops=dict(arrowstyle='->',
                                          color='red',
                                          lw=1.5))

        # Simplified legend cho không gian sạch hơn
        legend_elements = [Patch(facecolor='red', label='Đường xu hướng giá TB')]

        plt.legend(
            handles=legend_elements,
            loc='upper right',
            fontsize=10
        )

        plt.tight_layout()
        plt.show()

    def create_all_scatter_plots(self):
        """
        Tạo biểu đồ phân tán cho tất cả các level
        """
        if not self.level_data:
            return

        for level in sorted(self.level_data.keys()):
            self.create_scatter_plot_for_level(level)

    def run_complete_analysis(self):
        """
        Chạy phân tích hoàn chỉnh - phiên bản tối ưu
        """
        print("🚀 === BẮT ĐẦU PHÂN TÍCH ===")

        # 1. Load file
        if not self.select_and_load_file():
            return False

        # 2. Làm sạch dữ liệu
        if not self.clean_and_prepare_data():
            return False

        # 3. Phân tích theo level
        if not self.analyze_by_level():
            return False

        # 4. Hiển thị bảng đầy đủ
        self.show_all_summary_tables()

        # 5. Tạo biểu đồ
        self.create_all_scatter_plots()

        print("\n✅ === HOÀN THÀNH PHÂN TÍCH ===")
        return True


# HƯỚNG DẪN SỬ DỤNG
print("\n🎯 PHIÊN BẢN TỐI ỰU - HIỂN THỊ ĐẦY ĐỦ DATA:")
print("="*60)
print("✨ Cải tiến:")
print("   - Giảm thống kê verbose, chỉ in thông tin quan trọng")
print("   - Đảm bảo hiển thị TẤT CẢ dòng trong bảng")
print("   - Tối ưu hiển thị biểu đồ")

print("\n📁 CÁCH SỬ DỤNG:")
print("analyzer = StreetLevelScatterAnalyzer()")
print("analyzer.run_complete_analysis()")

print("\n🚀 BẮT ĐẦU PHÂN TÍCH:")
print("-"*30)

# Khởi tạo và chạy
analyzer = StreetLevelScatterAnalyzer()
analyzer.run_complete_analysis()