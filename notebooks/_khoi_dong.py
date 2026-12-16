"""Chạy ở ô đầu tiên của mọi notebook:   %run _khoi_dong.py

Làm 3 việc:
  1. Cho notebook dùng được code trong thư mục model/ (ví dụ: from features import build_panel)
  2. Đặt sẵn đường dẫn tới dữ liệu: ROOT, RAW, PROCESSED, OUTPUTS, FIGURES
  3. Cài đặt hiển thị bảng (Pandas) và biểu đồ (Matplotlib, Seaborn) cho đẹp, có tiếng Việt
"""
import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT / "model"))

from config import OUTPUTS, PILLARS, PROCESSED, RAW  # noqa: E402

FIGURES = OUTPUTS / "bieu_do"
FIGURES.mkdir(parents=True, exist_ok=True)

# Bảng: hiện đủ cột, số có dấu phẩy ngăn cách hàng nghìn, 2 chữ số thập phân
pd.set_option("display.max_columns", 50)
pd.set_option("display.width", 200)
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

# Biểu đồ: font có tiếng Việt, kích thước vừa màn hình
sns.set_theme(style="whitegrid", font="Segoe UI", rc={"figure.figsize": (10, 5), "figure.dpi": 110})
warnings.filterwarnings("ignore", category=FutureWarning)


def luu_hinh(ten: str):
    """Lưu biểu đồ đang vẽ vào outputs/bieu_do/<ten>.png (dùng cho báo cáo và slide)."""
    plt.savefig(FIGURES / f"{ten}.png", bbox_inches="tight", dpi=150)


print(f"Sẵn sàng. Thư mục dự án: {ROOT.name}")
