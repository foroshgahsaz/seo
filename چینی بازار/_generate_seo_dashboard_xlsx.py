#!/usr/bin/env python3
"""Generate full SEO operator Excel workbook for chinibazar.ir."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

OUTPUT = Path(__file__).resolve().parent / "داشبورد-پیشرفت-سئو-چینی-بازار.xlsx"

STATUSES = ("باقی‌مانده", "در حال انجام", "انجام شد", "منتظر dev", "لغو")
YES_NO = ("خیر", "بله")

# 24-article rollout order (شماره مقاله) → ماه ۱=۸، ماه ۲=۸، ماه ۳=۸
ROLLOUT_24 = [1, 8, 14, 15, 16, 17, 7, 4, 2, 9, 3, 18, 24, 5, 6, 27, 28, 29, 32, 46, 10, 48, 37, 38]
MONTH_BY_NUM = {}
for i, num in enumerate(ROLLOUT_24):
    MONTH_BY_NUM[num] = ("م۱", "م۲", "م۳")[i // 8]

ARTICLE_TITLES: dict[int, str] = {
    1: "راهنمای کامل خرید سرویس چینی ۱۴۰۵",
    2: "قیمت سرویس چینی ۱۴۰۵؛ عوامل مؤثر",
    3: "خرید سرویس چینی اقساطی",
    4: "سرویس ۶ نفره یا ۱۲ نفره",
    5: "قیمت سرویس ۶ نفره ۱۴۰۵",
    6: "قیمت سرویس ۱۲ نفره ۱۴۰۵",
    7: "مقایسه لورین و والاس",
    8: "بهترین برند سرویس چینی ایرانی",
    9: "راهنمای سرویس چینی جهیزیه",
    10: "خرید با اعتبار بانکی",
    11: "سرویس غذاخوری چینی vs پذیرایی",
    12: "سرویس ۳۱ پارچه",
    13: "سرویس ۱۰۸ پارچه",
    14: "خرید سرویس چینی لورین",
    15: "خرید سرویس چینی والاس",
    16: "خرید سرویس چینی فالکن",
    17: "خرید سرویس چینی هرمیتاژ",
    18: "خرید سرویس پردیس از چینی‌بازار",
    19: "لورین پلاتین",
    20: "لورین امپراطور",
    21: "والاس طلایی",
    22: "فالکن مارشال",
    23: "هرمیتاژ نیوبن",
    24: "مقایسه فالکن و هرمیتاژ",
    25: "مقایسه پردیس و لورین",
    26: "مقایسه والاس و فالکن",
    27: "راهنمای سرویس طرح طلایی",
    28: "سرویس طرح پلاتین",
    29: "تفاوت چینی و آرکوپال",
    30: "چینی، پرسلین، bone china",
    31: "چینی vs کریستال",
    32: "خرید ظروف چینی تکی",
    33: "سرویس ضد خش",
    34: "لبه طلایی؛ نگهداری",
    35: "سرویس ماکروویو",
    36: "مهمانی ۱۲ نفره",
    37: "۱۰ اشتباه رایج خرید",
    38: "تشخیص اصل بودن",
    39: "گارانتی و شکستگی",
    40: "هزینه ارسال",
    41: "دست دوم vs نو",
    42: "بودجه جهیزیه",
    43: "مینیمال vs کلاسیک",
    44: "هماهنگی رنگ میز",
    45: "خانه کوچک؛ ۶ نفره",
    46: "چینی ایرانی vs خارجی",
    47: "لیست جهیزیه ظروف",
    48: "کجا سرویس چینی بخریم",
    49: "فروشگاه تخصصی vs بازار",
    50: "خرید از چینی‌بازار",
    51: "مقایسه قیمت بین فروشگاه‌ها",
    52: "هدیه عروسی",
    53: "نوروز و پذیرایی",
    54: "سرویس سفید ساده",
    55: "گلدار vs طرح‌دار",
    56: "چیدمان روی میز",
    57: "ماشین ظرفشویی",
    58: "تعمیر شکستگی",
    59: "ذخیره‌سازی",
    60: "قیمت برندها پاییز ۱۴۰۵",
}


def article_priority(n: int) -> str:
    if n <= 13:
        return "S"
    if n <= 26:
        return "A"
    if n <= 36:
        return "A2"
    if n <= 47:
        return "B"
    if n <= 51:
        return "B2"
    return "C"


def article_month(n: int) -> str:
    return MONTH_BY_NUM.get(n, "بافر")


def article_file(n: int) -> str:
    return f"articles/{n:02d}-*.md (ریپو seo)"


# (id, phase, category, priority, title, owner)
OPERATIONAL: list[tuple[str, str, str, str, str, str]] = [
    ("F0-01", "0", "دسترسی", "P1", "دسترسی پنل ادمین (/admin)", "مدیریت"),
    ("F0-02", "0", "دسترسی", "P0", "ثبت Google Search Console — chinibazar.ir", "اپراتور"),
    ("F0-03", "0", "دسترسی", "P1", "دسترسی Matomo / گزارش bazdidyab.ir", "اپراتور"),
    ("F0-04", "0", "دسترسی", "P2", "دسترسی GA4", "اپراتور"),
    ("F0-05", "0", "دسترسی", "P1", "مسیر deploy / کانال تیکت Laravel", "مدیریت"),
    ("F0-06", "0", "Baseline", "P1", "GSC: Export Performance (۳ ماه)", "اپراتور"),
    ("F0-07", "0", "Baseline", "P1", "GSC: بررسی Coverage و Indexing", "اپراتور"),
    ("F0-08", "0", "Baseline", "P0", "GSC: ارسال sitemap.xml — Success", "اپراتور"),
    ("F0-09", "0", "Baseline", "P0", "ثبت مشکل duplicate www در گزارش", "اپراتور"),
    ("F0-10", "0", "Baseline", "P1", "پر کردن برگه Baseline در KPI", "اپراتور"),
    ("F0-11", "0", "آشنایی", "P2", "خواندن SEO-STRATEGY.md", "اپراتور"),
    ("F0-12", "0", "آشنایی", "P2", "خواندن 3-MONTH-SEO-PLAN.md", "اپراتور"),
    ("F0-13", "0", "آشنایی", "P2", "خواندن content-calendar ماه ۱–۳", "اپراتور"),
    ("F0-14", "0", "هماهنگی", "P0", "جلسه kickoff با مدیر + باز کردن تیکت P0", "اپراتور"),
    ("F1-01", "1", "فنی", "P0", "تیکت: ریدایرکت ۳۰۱ www → apex", "Dev"),
    ("F1-02", "1", "فنی", "P0", "تست www بعد deploy", "اپراتور"),
    ("F1-03", "1", "فنی", "P0", "تیکت: رفع JSON-LD محصول", "Dev"),
    ("F1-04", "1", "فنی", "P0", "Rich Results — ۳ محصول بدون خطا", "اپراتور"),
    ("F1-05", "1", "فنی", "P1", "تیکت: کش/کوکی robots و sitemap", "Dev"),
    ("F1-06", "1", "فنی", "P1", "تیکت: یکسان‌سازی slug (%20)", "Dev"),
    ("F1-07", "1", "فنی", "P1", "لیست URL با %20 به dev", "اپراتور"),
    ("F1-08", "1", "فنی", "P2", "تیکت: meta پویا دسته/برند", "Dev"),
    ("F1-09", "1", "فنی", "P2", "تیکت: حذف Livewire تکراری در head", "Dev"),
    ("F2-01", "2", "On-Page", "P0", "title + description صفحه اصلی", "اپراتور"),
    ("F2-02", "2", "On-Page", "P1", "og:image صفحه اصلی", "اپراتور"),
    ("F2-03", "2", "On-Page", "P0", "H1 سئو صفحه اصلی", "اپراتور"),
    ("F2-04", "2", "On-Page", "P1", "متا + intro لیست محصولات", "اپراتور"),
    ("F2-05", "2", "On-Page", "P2", "متا آرشیو مجله /blog", "اپراتور"),
    ("F2-06", "2", "On-Page", "P1", "اصلاح H1های تکراری درباره ما", "اپراتور"),
    ("F2-07", "2", "QA", "P1", "QA on-page: خانه", "اپراتور"),
    ("F2-08", "2", "QA", "P1", "QA on-page: دسته سرویس چینی", "اپراتور"),
    ("F2-09", "2", "QA", "P1", "QA on-page: محصول نمونه", "اپراتور"),
    ("F2-10", "2", "QA", "P1", "QA on-page: مجله", "اپراتور"),
    ("F4-01", "4", "لینک", "P1", "بلوک لینک فوتر/خانه (دسته، اقساط، مجله، برند)", "اپراتور"),
    ("F4-02", "4", "GSC", "P1", "Request indexing: خانه + ۵ URL پس از P0", "اپراتور"),
    ("F4-03", "4", "GSC", "P2", "بررسی Manual actions", "اپراتور"),
    ("F5-01", "5", "گزارش", "P1", "گزارش KPI پایان ۳ ماه", "اپراتور"),
    ("F5-02", "5", "گزارش", "P2", "جلسه ۳۰ دقیقه مدیریت", "اپراتور"),
    ("QA-01", "QA", "ممیزی", "P0", "تأیید: www → ۳۰۱", "اپراتور"),
    ("QA-02", "QA", "ممیزی", "P0", "تأیید: Rich Results محصول", "اپراتور"),
    ("QA-03", "QA", "ممیزی", "P0", "تأیید: متا خانه + og:image", "اپراتور"),
    ("QA-04", "QA", "ممیزی", "P1", "تأیید: دسته سرویس چینی", "اپراتور"),
    ("QA-05", "QA", "ممیزی", "P1", "تأیید: GSC بدون خطای schema", "اپراتور"),
]

PAGES: list[tuple[str, str, str, str]] = [
    ("PG-01", "Pillar", "P0", "صفحه/دسته سرویس چینی — متن، H1، FAQ، متا"),
    ("PG-02", "Pillar", "P0", "صفحه خرید اعتباری / اقساطی — متن نهایی + متا"),
    ("PG-03", "برند", "P1", "صفحه برند لورین — جدول مدل، FAQ"),
    ("PG-04", "برند", "P1", "صفحه برند والاس"),
    ("PG-05", "برند", "P1", "صفحه برند فالکن"),
    ("PG-06", "برند", "P1", "صفحه برند هرمیتاژ"),
    ("PG-07", "برند", "P1", "صفحه برند پردیس (+ FAQ تفاوت با رقیب هم‌نام)"),
    ("PG-08", "Dev", "P1", "Laravel: روت دسته pillar + فیلدهای SEO"),
    ("PG-09", "Dev", "P1", "Laravel: روت صفحات برند + مجله"),
    ("PG-10", "اعتماد", "P2", "بخش اعتماد: اصالت، ارسال، شکستگی"),
    ("PG-11", "On-Page", "P1", "متا + intro دسته والاس (categories/brands)"),
    ("PG-12", "On-Page", "P1", "متا + intro دسته لورین"),
    ("PG-13", "On-Page", "P1", "متا + intro دسته فالکن"),
    ("PG-14", "On-Page", "P2", "تقویت intro /how-to-buy و /plans"),
]

TECH_AUDIT: list[tuple[str, str, str, str]] = [
    ("T-01", "P0", "فنی", "ریدایرکت www به non-www"),
    ("T-02", "P0", "فنی", "JSON-LD محصول معتبر + image"),
    ("T-03", "P1", "فنی", "کش مناسب HTML/استاتیک؛ بدون no-store سراسری"),
    ("T-04", "P1", "فنی", "یک URL canonical برای هر محصول"),
    ("T-05", "P1", "فنی", "اسلاگ دسته‌های خوانا (۳۰۱ از loazm-*)"),
    ("T-06", "P2", "فنی", "ادغام صفحات bajet تکراری"),
    ("T-07", "P2", "فنی", "noindex فیلترهای query در لیست محصول"),
    ("T-08", "P2", "فنی", "BreadcrumbList schema"),
    ("T-09", "P2", "فنی", "Organization / WebSite schema سایت"),
    ("T-10", "P3", "فنی", "حذف X-Powered-By"),
    ("T-11", "P1", "On-Page", "متا اختصاصی همه دسته‌های پول‌ساز"),
    ("T-12", "P1", "On-Page", "og:image همه قالب‌های اصلی"),
    ("T-13", "P2", "On-Page", "یکدست canonical با / انتها"),
    ("T-14", "P2", "عملکرد", "بهبود TTFB / کش Laravel"),
    ("T-15", "P2", "عملکرد", "بهینه CSS/JS (defer, CDN)"),
]

CALENDAR: list[tuple[str, str, str, str, str]] = [
    ("M1-01", "م۱", "هفته۱", "P1", "لیست محصولات فعال به تفکیک ۵ برند"),
    ("M1-02", "م۱", "هفته۱", "P1", "تحلیل رقبا: نیک چینی، پردیس چینی، چینی زرین"),
    ("M1-03", "م۱", "هفته۱", "P1", "Dev: staging روت دسته + اعتباری"),
    ("M1-04", "م۱", "هفته۲", "P1", "راه‌اندازی آرشیو مجله در Laravel"),
    ("M1-05", "م۱", "هفته۲", "P2", "عکاسی/تصویر ۱۰ محصول پرفروش"),
    ("M1-06", "م۱", "هفته۳", "P1", "مقالات م۱ — تکمیل ۸ عدد (برگه مقالات)"),
    ("M1-07", "م۱", "هفته۳", "P1", "بهینه ۱۰+۱۰ محصول لورین/والاس"),
    ("M1-08", "م۱", "هفته۴", "P1", "جمع KPI ماه ۱ + جلسه انحراف ۳۰ دقیقه"),
    ("M2-01", "م۲", "هفته۵", "P1", "بهینه ۱۵ محصول فالکن"),
    ("M2-02", "م۲", "هفته۶", "P1", "بهینه ۱۵ محصول هرمیتاژ/مختلط"),
    ("M2-03", "م۲", "هفته۷", "P1", "بهینه ۱۰ محصول پردیس"),
    ("M2-04", "م۲", "هفته۸", "P1", "KPI ماه ۲ + بررسی ورودی صفحات برند"),
    ("M3-01", "م۳", "هفته۹", "P1", "بهینه محصولات اولویت‌دار باقی‌مانده"),
    ("M3-02", "م۳", "هفته۱۰", "P1", "لینک داخلی مقالات قدیمی → برندهای جدید"),
    ("M3-03", "م۳", "هفته۱۱", "P1", "به‌روز title/meta برای ۵ URL پرایمپرشن"),
    ("M3-04", "م۳", "هفته۱۲", "P1", "تکمیل KPI-REPORT + پیشنهاد فاز بعد"),
]

PHASE_LABELS = {
    "0": "فاز ۰ — دسترسی",
    "1": "فاز ۱ — فنی",
    "2": "فاز ۲ — On-Page",
    "4": "فاز ۴ — GSC",
    "5": "فاز ۵ — گزارش",
    "QA": "QA نهایی",
}


@dataclass
class Track:
    name: str
    sheet: str
    status_col: str
    last_row: int


TRACKS: list[Track] = []


def style_header(ws, row: int, cols: int) -> None:
    fill = PatternFill("solid", fgColor="1F4E79")
    font = Font(bold=True, color="FFFFFF", size=11)
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def pct_formula(sheet: str, col: str, last_row: int) -> str:
    r = f"{sheet}!${col}$2:${col}${last_row}"
    return (
        f'IFERROR(COUNTIF({r},"انجام شد")/(COUNTA({r})-COUNTIF({r},"لغو")),0)'
    )


def add_status_validation(ws, col_letter: str, last_row: int) -> None:
    dv = DataValidation(
        type="list",
        formula1=f'"{",".join(STATUSES)}"',
        allow_blank=False,
    )
    ws.add_data_validation(dv)
    dv.add(f"{col_letter}2:{col_letter}{last_row}")


def add_yesno_validation(ws, col_letter: str, last_row: int) -> None:
    dv = DataValidation(type="list", formula1=f'"{",".join(YES_NO)}"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{col_letter}2:{col_letter}{last_row}")


def build_standard_sheet(
    wb: Workbook,
    name: str,
    headers: tuple[str, ...],
    rows: list[tuple],
    status_col_idx: int,
    widths: tuple[int, ...],
    table_name: str,
) -> int:
    ws = wb.create_sheet(name)
    ws.sheet_view.rightToLeft = True
    ws.append(headers)
    style_header(ws, 1, len(headers))
    for row in rows:
        base = list(row)
        while len(base) < len(headers) - 1:
            base.append("")
        base.append("باقی‌مانده")
        if len(base) < len(headers):
            extras = ["", ""][: len(headers) - len(base)]
            base.extend(extras)
        ws.append(base[: len(headers)])
    last_row = len(rows) + 1
    status_letter = get_column_letter(status_col_idx)
    add_status_validation(ws, status_letter, last_row)
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    end_col = get_column_letter(len(headers))
    ws.auto_filter.ref = f"A1:{end_col}{last_row}"
    tab = Table(displayName=table_name, ref=f"A1:{end_col}{last_row}")
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(tab)
    TRACKS.append(Track(name, name, status_letter, last_row))
    return last_row


def build_operational_sheet(wb: Workbook) -> None:
    headers = (
        "شناسه",
        "فاز",
        "دسته",
        "اولویت",
        "عنوان کار",
        "مسئول",
        "وضعیت",
        "تاریخ",
        "لینک شاهد",
        "یادداشت",
    )
    rows = [(t[0], t[1], t[2], t[3], t[4], t[5]) for t in OPERATIONAL]
    build_standard_sheet(
        wb,
        "وظایف_عملیاتی",
        headers,
        rows,
        7,
        (10, 5, 12, 8, 48, 12, 14, 11, 28, 22),
        "OpsTable",
    )


def build_articles_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("مقالات")
    ws.sheet_view.rightToLeft = True
    headers = (
        "شماره",
        "اولویت",
        "ماه هدف",
        "عنوان",
        "فایل منبع (ریپو)",
        "مسئول",
        "وضعیت انتشار",
        "URL منتشرشده",
        "لینک ۳تایی",
        "تصویر شاخص",
        "یادداشت",
    )
    ws.append(headers)
    style_header(ws, 1, len(headers))
    for n in range(1, 61):
        ws.append(
            [
                n,
                article_priority(n),
                article_month(n),
                ARTICLE_TITLES[n],
                f"articles/{n:02d}-....md",
                "اپراتور",
                "باقی‌مانده",
                "",
                "خیر",
                "خیر",
                "",
            ]
        )
    last_row = 61
    add_status_validation(ws, "G", last_row)
    add_yesno_validation(ws, "I", last_row)
    add_yesno_validation(ws, "J", last_row)
    widths = (6, 8, 8, 36, 22, 10, 14, 32, 10, 12, 20)
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:K{last_row}"
    tab = Table(displayName="ArticlesTable", ref=f"A1:K{last_row}")
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium7", showRowStripes=True)
    ws.add_table(tab)
    TRACKS.append(Track("مقالات", "مقالات", "G", last_row))


def build_pages_sheet(wb: Workbook) -> None:
    headers = ("شناسه", "نوع", "اولویت", "عنوان", "مسئول", "وضعیت", "URL", "یادداشت")
    rows = [(p[0], p[1], p[2], p[3], "محتوا/Dev",) for p in PAGES]
    build_standard_sheet(
        wb,
        "صفحات_برند",
        headers,
        rows,
        6,
        (8, 10, 8, 44, 12, 14, 30, 20),
        "PagesTable",
    )


def build_products_sheet(wb: Workbook) -> None:
    headers = (
        "بچ",
        "ماه",
        "تعداد هدف",
        "برند/توضیح",
        "مسئول",
        "وضعیت",
        "تعداد واقعی",
        "یادداشت",
    )
    rows = []
    for i in range(1, 21):
        month = "م۱" if i <= 5 else ("م۲" if i <= 12 else "م۳")
        rows.append((f"PR-{i:02d}", month, 10, f"۱۰ محصول — بچ {i}", "اپراتور"))
    build_standard_sheet(
        wb,
        "بهینه_محصول",
        headers,
        rows,
        6,
        (8, 6, 10, 28, 12, 14, 12, 22),
        "ProductsTable",
    )


def build_tech_sheet(wb: Workbook) -> None:
    headers = ("شناسه", "اولویت", "دسته", "مورد ممیزی", "مسئول", "وضعیت", "یادداشت")
    rows = [(t[0], t[1], t[2], t[3], "Dev/اپراتور") for t in TECH_AUDIT]
    build_standard_sheet(
        wb,
        "ممیزی_فنی",
        headers,
        rows,
        6,
        (8, 8, 12, 40, 14, 14, 24),
        "TechTable",
    )


def build_calendar_sheet(wb: Workbook) -> None:
    headers = ("شناسه", "ماه", "هفته", "اولویت", "کار", "مسئول", "وضعیت", "یادداشت")
    rows = [(c[0], c[1], c[2], c[3], c[4], "اپراتور") for c in CALENDAR]
    build_standard_sheet(
        wb,
        "تقویم_اجرایی",
        headers,
        rows,
        7,
        (8, 5, 8, 8, 44, 12, 14, 20),
        "CalTable",
    )


def build_kpi_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("KPI")
    ws.sheet_view.rightToLeft = True
    ws["A1"] = "شاخص‌های کلیدی — هدف ۳ ماهه"
    ws["A1"].font = Font(bold=True, size=14)
    ws.append([])
    headers = ("شاخص", "هدف", "واقعی", "درصد تحقق", "یادداشت")
    ws.append(headers)
    style_header(ws, 3, 5)
    kpis = [
        ("مقالات منتشرشده (تجمعی)", 24, "=COUNTIF(مقالات!G:G,\"انجام شد\")"),
        ("مقالات ماه ۱ (هدف ۸)", 8, "=COUNTIFS(مقالات!C:C,\"م۱\",مقالات!G:G,\"انجام شد\")"),
        ("مقالات ماه ۲ (هدف ۸)", 8, "=COUNTIFS(مقالات!C:C,\"م۲\",مقالات!G:G,\"انجام شد\")"),
        ("مقالات ماه ۳ (هدف ۸)", 8, "=COUNTIFS(مقالات!C:C,\"م۳\",مقالات!G:G,\"انجام شد\")"),
        ("صفحات برند کامل", 5, "=COUNTIFS(صفحات_برند!B:B,\"برند\",صفحات_برند!F:F,\"انجام شد\")"),
        ("صفحات pillar (دسته+اعتباری)", 2, '=COUNTIFS(صفحات_برند!B:B,"Pillar",صفحات_برند!F:F,"انجام شد")'),
        ("بچ محصول انجام‌شده (×۱۰ تقریبی)", 20, "=COUNTIF(بهینه_محصول!F:F,\"انجام شد\")"),
        ("وظایف P0 انجام‌شده", 0, '=COUNTIFS(وظایف_عملیاتی!D:D,"P0",وظایف_عملیاتی!G:G,"انجام شد")+COUNTIFS(ممیزی_فنی!B:B,"P0",ممیزی_فنی!F:F,"انجام شد")'),
    ]
    row = 4
    for label, target, actual_formula in kpis:
        ws.cell(row=row, column=1, value=label)
        ws.cell(row=row, column=2, value=target)
        ws.cell(row=row, column=3, value=actual_formula)
        ws.cell(row=row, column=4, value=f"=IF(B{row}=0,\"—\",C{row}/B{row})")
        ws.cell(row=row, column=4).number_format = "0.0%"
        row += 1
    ws.column_dimensions["A"].width = 38
    ws.column_dimensions["B"].width = 10
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 14
    ws.column_dimensions["E"].width = 24

    ws.cell(row=row + 1, column=1, value="Baseline — Sessions ارگانیک (۳۰ روز)")
    ws.cell(row=row + 1, column=1).font = Font(bold=True)
    for i, h in enumerate(("تاریخ ثبت", "Sessions", "محصول فعال", "با متن >۱۵۰ کلمه"), start=1):
        ws.cell(row=row + 2, column=i, value=h)
    style_header(ws, row + 2, 4)


def build_weekly_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("گزارش_هفتگی")
    ws.sheet_view.rightToLeft = True
    headers = (
        "هفته",
        "کارهای انجام‌شده",
        "کلیک GSC",
        "ایمپرشن",
        "۳ Query",
        "مقالات جدید",
        "محصول بهینه",
        "مسدودکننده",
        "برنامه بعد",
    )
    ws.append(headers)
    style_header(ws, 1, len(headers))
    for w in range(1, 13):
        ws.append([f"هفته {w}", "", "", "", "", "", "", "", ""])
    widths = (10, 36, 10, 10, 22, 10, 10, 18, 28)
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def build_tickets_sheet(wb: Workbook) -> None:
    headers = (
        "شماره تیکت",
        "اولویت",
        "موضوع",
        "مسئول Dev",
        "وضعیت",
        "تاریخ باز",
        "تاریخ بسته",
        "لینک",
    )
    presets = [
        ("", "P0", "Redirect www → chinibazar.ir", ""),
        ("", "P0", "Fix Product JSON-LD schema", ""),
        ("", "P1", "Cache / session on robots & sitemap", ""),
        ("", "P1", "Product slug normalize (%20)", ""),
        ("", "P2", "Dynamic meta templates", ""),
    ]
    rows = [(p[0], p[1], p[2], p[3]) for p in presets]
    build_standard_sheet(
        wb,
        "تیکت_dev",
        headers,
        rows,
        5,
        (12, 8, 36, 14, 14, 12, 12, 28),
        "TicketsTable",
    )


def build_dashboard(wb: Workbook) -> None:
    ws = wb.create_sheet("داشبورد", 0)
    ws.sheet_view.rightToLeft = True
    ws["A1"] = "داشبورد جامع سئو — چینی بازار"
    ws["A1"].font = Font(bold=True, size=16, color="1F4E79")
    ws.merge_cells("A1:F1")
    ws["A2"] = "درصد «انجام شد» / (کل − لغو) — هر بخش در برگه مربوط به‌روز شود."
    ws.merge_cells("A2:F2")

    labels = [
        ("عملیاتی + QA", "وظایف_عملیاتی"),
        ("مقالات (۶۰)", "مقالات"),
        ("صفحات و برند", "صفحات_برند"),
        ("بهینه محصول (۲۰ بچ)", "بهینه_محصول"),
        ("ممیزی فنی", "ممیزی_فنی"),
        ("تقویم ۳ ماهه", "تقویم_اجرایی"),
        ("تیکت Dev", "تیکت_dev"),
    ]
    track_map = {t.sheet: t for t in TRACKS}

    ws["A4"] = "پیشرفت میانگین هفت بخش اصلی:"
    ws["A4"].font = Font(bold=True, size=12)
    parts = []
    start = 6
    ws.cell(row=5, column=1, value="بخش")
    ws.cell(row=5, column=2, value="درصد")
    ws.cell(row=5, column=3, value="انجام / کل")
    style_header(ws, 5, 3)
    for i, (label, sheet) in enumerate(labels):
        r = start + i
        tr = track_map[sheet]
        p = pct_formula(tr.sheet, tr.status_col, tr.last_row)
        ws.cell(row=r, column=1, value=label)
        ws.cell(row=r, column=2, value=f"={p}")
        ws.cell(row=r, column=2).number_format = "0.0%"
        sr = f"{tr.sheet}!${tr.status_col}$2:${tr.status_col}${tr.last_row}"
        ws.cell(
            row=r,
            column=3,
            value=f'=COUNTIF({sr},"انجام شد")&" / "&(COUNTA({sr})-COUNTIF({sr},"لغو"))',
        )
        parts.append(f"{get_column_letter(2)}{r}")
        ws.conditional_formatting.add(
            f"B{r}",
            DataBarRule(
                start_type="num",
                start_value=0,
                end_type="num",
                end_value=1,
                color="638EC6",
            ),
        )

    end_summary = start + len(labels) - 1
    ws["A14"] = "میانگین کل پروژه:"
    ws["A14"].font = Font(bold=True, size=13)
    ws["B14"] = f"=AVERAGE(B{start}:B{end_summary})"
    ws["B14"].number_format = "0.0%"
    ws["B14"].font = Font(bold=True, size=16, color="006100")

    ws["D4"] = "اهداف سریع (از KPI)"
    ws["D4"].font = Font(bold=True)
    ws["D5"] = "مقالات منتشر:"
    ws["E5"] = '=COUNTIF(مقالات!G:G,"انجام شد")&" / 24 هدف برنامه"'
    ws["D6"] = "برندها:"
    ws["E6"] = '=COUNTIFS(صفحات_برند!B:B,"برند",صفحات_برند!F:F,"انجام شد")&" / 5"'
    ws["D7"] = "P0 باز (عملیاتی+فنی):"
    ws["E7"] = (
        '=COUNTIFS(وظایف_عملیاتی!D:D,"P0",وظایف_عملیاتی!G:G,"<>انجام شد",وظایف_عملیاتی!G:G,"<>لغو")'
        "+COUNTIFS(ممیزی_فنی!B:B,\"P0\",ممیزی_فنی!F:F,\"<>انجام شد\",ممیزی_فنی!F:F,\"<>لغو\")"
    )

    ws["A16"] = "فازهای وظایف عملیاتی"
    style_header(ws, 17, 5)
    for col, h in enumerate(("فاز", "عنوان", "کل", "انجام", "درصد"), start=1):
        ws.cell(row=17, column=col, value=h)
    ops = "وظایف_عملیاتی"
    ops_last = track_map[ops].last_row
    pr = f"{ops}!$B$2:$B${ops_last}"
    sr = f"{ops}!$G$2:$G${ops_last}"
    r0 = 18
    for i, ph in enumerate(["0", "1", "2", "4", "5", "QA"]):
        r = r0 + i
        ws.cell(row=r, column=1, value=ph)
        ws.cell(row=r, column=2, value=PHASE_LABELS.get(ph, ph))
        ws.cell(row=r, column=3, value=f'=COUNTIF({pr},"{ph}")')
        ws.cell(row=r, column=4, value=f'=COUNTIFS({pr},"{ph}",{sr},"انجام شد")')
        ws.cell(row=r, column=5, value=f"=IF(C{r}=0,0,D{r}/C{r})")
        ws.cell(row=r, column=5).number_format = "0.0%"

    chart = BarChart()
    chart.title = "پیشرفت بخش‌ها"
    chart.type = "col"
    data = Reference(ws, min_col=2, min_row=start, max_row=end_summary)
    cats = Reference(ws, min_col=1, min_row=start, max_row=end_summary)
    chart.add_data(data, titles_from_data=False)
    chart.set_categories(cats)
    chart.height = 12
    chart.width = 18
    ws.add_chart(chart, "G5")

    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 12
    ws.column_dimensions["C"].width = 14
    ws.column_dimensions["D"].width = 22
    ws.column_dimensions["E"].width = 28


def build_help_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("راهنما")
    ws.sheet_view.rightToLeft = True
    lines = [
        "راهنمای اکسل کامل اپراتور — چینی بازار",
        "",
        "ترتیب کار پیشنهادی:",
        "  ۱) وظایف_عملیاتی از فاز ۰",
        "  ۲) تیکت_dev + ممیزی_فنی همزمان با فاز ۱",
        "  ۳) صفحات_برند و بهینه_محصول",
        "  ۴) مقالات طبق ستون «ماه هدف» (م۱=۸ مقاله اول برنامه)",
        "  ۵) تقویم_اجرایی + گزارش_هفتگی هر جمعه",
        "  ۶) داشبورد و KPI برای مدیر",
        "",
        "وضعیت‌ها: باقی‌مانده | در حال انجام | انجام شد | منتظر dev | لغو",
        "فقط «انجام شد» در درصد لحاظ می‌شود. «لغو» از مخرج حذف می‌شود.",
        "",
        "مقالات: پس از انتشار CMS، URL را بزنید؛ لینک ۳تایی و تصویر = بله/خیر",
        "",
        "اشتراک: Google Drive / OneDrive — یک فایل برای مدیر و اپراتور",
        "",
        "بازتولید فایل خالی از ریپو: python3 _generate_seo_dashboard_xlsx.py",
        "(هشدار: اجرای مجدد وضعیت‌های پرشده را پاک می‌کند — فقط برای نسخه اول)",
    ]
    for i, line in enumerate(lines, start=1):
        ws.cell(row=i, column=1, value=line)
    ws.column_dimensions["A"].width = 95
    ws["A1"].font = Font(bold=True, size=14)


def main() -> None:
    global TRACKS
    TRACKS = []
    wb = Workbook()
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]
    build_operational_sheet(wb)
    build_articles_sheet(wb)
    build_pages_sheet(wb)
    build_products_sheet(wb)
    build_tech_sheet(wb)
    build_calendar_sheet(wb)
    build_tickets_sheet(wb)
    build_kpi_sheet(wb)
    build_weekly_sheet(wb)
    build_dashboard(wb)
    build_help_sheet(wb)
    wb.save(OUTPUT)
    total_rows = sum(t.last_row - 1 for t in TRACKS)
    print(f"Wrote {OUTPUT}")
    print(f"  Tracks: {len(TRACKS)}, ~{total_rows} checklist rows")


if __name__ == "__main__":
    main()