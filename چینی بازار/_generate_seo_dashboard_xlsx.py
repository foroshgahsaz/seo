#!/usr/bin/env python3
"""Generate SEO operator progress Excel for chinibazar.ir project."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

OUTPUT = Path(__file__).resolve().parent / "داشبورد-پیشرفت-سئو-چینی-بازار.xlsx"

STATUSES = ("باقی‌مانده", "در حال انجام", "انجام شد", "منتظر dev", "لغو")

# (id, phase, category, priority, title, owner)
TASKS: list[tuple[str, str, str, str, str, str]] = [
    # فاز ۰
    ("F0-01", "0", "دسترسی", "P1", "دریافت دسترسی پنل ادمین (/admin)", "مدیریت"),
    ("F0-02", "0", "دسترسی", "P0", "ثبت و تأیید Google Search Console (chinibazar.ir)", "اپراتور"),
    ("F0-03", "0", "دسترسی", "P1", "دسترسی Matomo یا دریافت گزارش bazdidyab.ir", "اپراتور"),
    ("F0-04", "0", "دسترسی", "P2", "دسترسی GA4 (در صورت وجود)", "اپراتور"),
    ("F0-05", "0", "دسترسی", "P1", "مسیر استقرار / تیکت dev برای تیم Laravel", "مدیریت"),
    ("F0-06", "0", "Baseline", "P1", "Export Top pages از GSC (۳ ماه)", "اپراتور"),
    ("F0-07", "0", "Baseline", "P1", "بررسی Coverage / Indexing در GSC", "اپراتور"),
    ("F0-08", "0", "Baseline", "P0", "ارسال sitemap.xml در GSC — وضعیت Success", "اپراتور"),
    ("F0-09", "0", "Baseline", "P0", "مستندسازی مشکل www (دو نسخه ۲۰۰)", "اپراتور"),
    ("F0-10", "0", "Baseline", "P1", "پر کردن baseline در KPI-REPORT-TEMPLATE", "اپراتور"),
    ("F0-11", "0", "آشنایی", "P2", "مطالعه SEO-STRATEGY.md", "اپراتور"),
    ("F0-12", "0", "آشنایی", "P2", "مطالعه 3-MONTH-SEO-PLAN.md", "اپراتور"),
    ("F0-13", "0", "آشنایی", "P2", "مطالعه content-calendar/month-01.md", "اپراتور"),
    ("F0-14", "0", "آشنایی", "P2", "مطالعه articles/README.md", "اپراتور"),
    ("F0-15", "0", "هماهنگی", "P0", "گزارش شروع به مدیر + باز کردن تیکت‌های P0 dev", "اپراتور"),
    # فاز ۱ — فنی
    ("F1-01", "1", "فنی", "P0", "تیکت dev: ریدایرکت ۳۰۱ www → chinibazar.ir", "اپراتور"),
    ("F1-02", "1", "فنی", "P0", "تست پس از deploy: curl/www فقط ریدایرکت", "اپراتور"),
    ("F1-03", "1", "فنی", "P0", "تیکت dev: رفع JSON-LD محصول (@context + image)", "اپراتور"),
    ("F1-04", "1", "فنی", "P0", "Rich Results Test روی ۳ URL محصول — بدون خطا", "اپراتور"),
    ("F1-05", "1", "فنی", "P1", "تیکت dev: کش/کوکی — robots و sitemap بدون سشن", "اپراتور"),
    ("F1-06", "1", "فنی", "P1", "تیکت dev: یکسان‌سازی slug محصول (بدون %20)", "اپراتور"),
    ("F1-07", "1", "فنی", "P1", "ارسال لیست URLهای %20 از sitemap به dev", "اپراتور"),
    ("F1-08", "1", "فنی", "P2", "تیکت dev: حذف استایل تکراری Livewire در head", "اپراتور"),
    ("F1-09", "1", "فنی", "P2", "تیکت dev: قالب meta پویا برای دسته/برند/لیست", "Dev"),
    # فاز ۲ — on-page
    ("F2-01", "2", "On-Page", "P0", "اعمال title و meta description صفحه اصلی", "اپراتور"),
    ("F2-02", "2", "On-Page", "P1", "افزودن og:image صفحه اصلی (۱۲۰۰×۶۳۰)", "اپراتور"),
    ("F2-03", "2", "On-Page", "P0", "H1 سئو در صفحه اصلی", "اپراتور"),
    ("F2-04", "2", "On-Page", "P1", "متن + متا دسته سرویس چینی", "محتوا"),
    ("F2-05", "2", "On-Page", "P1", "متن + متا صفحه/دسته والاس", "محتوا"),
    ("F2-06", "2", "On-Page", "P1", "متن + متا صفحه/دسته لورین", "محتوا"),
    ("F2-07", "2", "On-Page", "P1", "متن + متا دسته فالکن", "محتوا"),
    ("F2-08", "2", "On-Page", "P2", "تقویت intro صفحه how-to-buy / plans", "محتوا"),
    ("F2-09", "2", "On-Page", "P1", "اصلاح چند H1 در صفحه درباره ما", "اپراتور"),
    ("F2-10", "2", "On-Page", "P1", "متا اختصاصی صفحه لیست محصولات (/products)", "اپراتور"),
    ("F2-11", "2", "On-Page", "P2", "متا اختصاصی آرشیو مجله (/blog)", "اپراتور"),
    ("F2-12", "2", "QA", "P1", "QA on-page: خانه (title/desc/H1/canonical)", "اپراتور"),
    ("F2-13", "2", "QA", "P1", "QA on-page: دسته سرویس چینی", "اپراتور"),
    ("F2-14", "2", "QA", "P1", "QA on-page: یک محصول نمونه", "اپراتور"),
    ("F2-15", "2", "QA", "P1", "QA on-page: مجله", "اپراتور"),
    # فاز ۳ — محتوا ماه ۱
    ("F3-01", "3", "مجله", "P1", "راه‌اندازی/تأیید آرشیو مجله در سایت", "Dev"),
    ("F3-02", "3", "مجله", "P0", "انتشار مقاله 01 راهنمای خرید سرویس چینی", "اپراتور"),
    ("F3-03", "3", "مجله", "P0", "انتشار مقاله 03 خرید اقساطی سرویس چینی", "اپراتور"),
    ("F3-04", "3", "مجله", "P1", "انتشار مقاله 07 مقایسه لورین و والاس", "اپراتور"),
    ("F3-05", "3", "مجله", "P1", "انتشار مقاله 14 خرید سرویس لورین", "اپراتور"),
    ("F3-06", "3", "مجله", "P1", "انتشار مقاله 50 خرید از چینی بازار", "اپراتور"),
    ("F3-07", "3", "مجله", "P1", "لینک داخلی ۳تایی در هر مقاله منتشرشده", "اپراتور"),
    ("F3-08", "3", "محصول", "P1", "به‌روزرسانی متن سئو — دسته اول ۱۰ محصول", "اپراتور"),
    ("F3-09", "3", "محصول", "P1", "به‌روزرسانی متن سئو — دسته دوم ۱۰ محصول", "اپراتور"),
    ("F3-10", "3", "محصول", "P1", "به‌روزرسانی متن سئو — دسته سوم ۱۰ محصول", "اپراتور"),
    ("F3-11", "3", "محصول", "P1", "به‌روزرسانی متن سئو — دسته چهارم ۱۰ محصول", "اپراتور"),
    ("F3-12", "3", "محصول", "P1", "به‌روزرسانی متن سئو — دسته پنجم ۱۰ محصول (جمع ۵۰)", "اپراتور"),
    ("F3-13", "3", "تقویم م۱", "P1", "تحلیل رقبا: نیک چینی، پردیس چینی، چینی زرین", "اپراتور"),
    ("F3-14", "3", "تقویم م۱", "P1", "نگارش/انتشار صفحه خرید اعتباری (متن نهایی)", "محتوا"),
    ("F3-15", "3", "تقویم م۱", "P1", "صفحه برند لورین (جدول مدل، FAQ)", "محتوا"),
    ("F3-16", "3", "تقویم م۱", "P1", "صفحه برند والاس", "محتوا"),
    ("F3-17", "3", "تقویم م۱", "P2", "عکاسی یا تصویر شاخص ۱۰ محصول پرفروش", "مدیریت"),
    # فاز ۴
    ("F4-01", "4", "لینک داخلی", "P1", "بلوک لینک فوتر: دسته، اقساطی، مجله، برندها", "اپراتور"),
    ("F4-02", "4", "GSC", "P1", "گزارش هفتگی ۱: Performance + ۵ query", "اپراتور"),
    ("F4-03", "4", "GSC", "P1", "گزارش هفتگی ۲: Indexing / Excluded", "اپراتور"),
    ("F4-04", "4", "GSC", "P1", "گزارش هفتگی ۳: Core Web Vitals (در صورت داده)", "اپراتور"),
    ("F4-05", "4", "GSC", "P1", "گزارش هفتگی ۴: بهبود CTR صفحات ضعیف", "اپراتور"),
    ("F4-06", "4", "GSC", "P0", "Request indexing پس از رفع P0: خانه + ۵ URL مهم", "اپراتور"),
    ("F4-07", "4", "GSC", "P2", "بررسی Manual actions در GSC", "اپراتور"),
    # فاز ۵ — پایان دوره
    ("F5-01", "5", "ماه ۲", "P1", "اجرای تقویم content-calendar/month-02.md", "اپراتور"),
    ("F5-02", "5", "ماه ۳", "P1", "اجرای تقویم content-calendar/month-03.md", "اپراتور"),
    ("F5-03", "5", "گزارش", "P1", "گزارش KPI پایان دوره (KPI-REPORT-TEMPLATE)", "اپراتور"),
    ("F5-04", "5", "گزارش", "P2", "جلسه مدیریت با سند-جلسه-مدیریت.md", "اپراتور"),
    ("F5-05", "5", "محتوا", "P1", "هدف ماه ۲: ۸ مقاله اضافی (علاوه بر ۵ اول)", "اپراتور"),
    ("F5-06", "5", "محتوا", "P1", "هدف: ۸۰٪ محصولات فعال با توضیح سئو", "اپراتور"),
    # ممیزی — QA نهایی کلیدی
    ("QA-01", "QA", "ممیزی", "P0", "تأیید نهایی: www فقط ۳۰۱", "اپراتور"),
    ("QA-02", "QA", "ممیزی", "P0", "تأیید نهایی: Rich Results محصول", "اپراتور"),
    ("QA-03", "QA", "ممیزی", "P0", "تأیید نهایی: متا خانه + og:image", "اپراتور"),
    ("QA-04", "QA", "ممیزی", "P1", "تأیید نهایی: دسته سرویس چینی", "اپراتور"),
    ("QA-05", "QA", "ممیزی", "P1", "تأیید نهایی: GSC بدون خطای اسکیما", "اپراتور"),
]

PHASE_LABELS = {
    "0": "فاز ۰ — دسترسی و baseline",
    "1": "فاز ۱ — فنی (dev)",
    "2": "فاز ۲ — On-Page",
    "3": "فاز ۳ — محتوا ماه ۱",
    "4": "فاز ۴ — GSC و لینک داخلی",
    "5": "فاز ۵ — ماه ۲ و ۳",
    "QA": "چک نهایی ممیزی",
}


def style_header(ws, row: int, cols: int) -> None:
    fill = PatternFill("solid", fgColor="1F4E79")
    font = Font(bold=True, color="FFFFFF", size=11)
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def build_tasks_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("وظایف", 1)
    ws.sheet_view.rightToLeft = True

    headers = (
        "شناسه",
        "فاز",
        "دسته",
        "اولویت",
        "عنوان کار",
        "مسئول",
        "وضعیت",
        "تاریخ انجام",
        "لینک شاهد",
        "یادداشت",
    )
    ws.append(headers)
    style_header(ws, 1, len(headers))

    for t in TASKS:
        ws.append([t[0], t[1], t[2], t[3], t[4], t[5], "باقی‌مانده", "", "", ""])

    last_row = len(TASKS) + 1
    col_widths = (10, 6, 14, 8, 52, 12, 14, 12, 28, 24)
    for i, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    dv = DataValidation(
        type="list",
        formula1=f'"{",".join(STATUSES)}"',
        allow_blank=False,
    )
    dv.error = "یکی از وضعیت‌های لیست را انتخاب کنید."
    dv.prompt = "وضعیت کار را انتخاب کنید"
    ws.add_data_validation(dv)
    dv.add(f"G2:G{last_row}")

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:J{last_row}"

    tab = Table(displayName="TasksTable", ref=f"A1:J{last_row}")
    tab.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False,
    )
    ws.add_table(tab)

    for row in range(2, last_row + 1):
        ws.cell(row=row, column=5).alignment = Alignment(wrap_text=True, vertical="top")


def build_dashboard_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("داشبورد", 0)
    ws.sheet_view.rightToLeft = True
    last_row = len(TASKS) + 1
    tasks = "وظایف"
    status_range = f"{tasks}!$G$2:$G${last_row}"
    phase_range = f"{tasks}!$B$2:$B${last_row}"
    priority_range = f"{tasks}!$D$2:$D${last_row}"

    title_font = Font(bold=True, size=16, color="1F4E79")
    ws["A1"] = "داشبورد پیشرفت سئو — چینی بازار (chinibazar.ir)"
    ws["A1"].font = title_font
    ws.merge_cells("A1:F1")

    ws["A2"] = "پروژه: بسته چینی بازار — اپراتور وضعیت «انجام شد» را در برگه وظایف ثبت می‌کند."
    ws.merge_cells("A2:F2")

    ws["A4"] = "پیشرفت کلی (بدون «لغو»):"
    ws["A4"].font = Font(bold=True, size=12)
    # Done / (Total - Cancelled)
    ws["B4"] = (
        f'=IFERROR(COUNTIF({status_range},"انجام شد")/(COUNTA({status_range})-COUNTIF({status_range},"لغو")),0)'
    )
    ws["B4"].number_format = "0.0%"
    ws["B4"].font = Font(bold=True, size=18, color="006100")

    ws["D4"] = "انجام‌شده:"
    ws["E4"] = f'=COUNTIF({status_range},"انجام شد")'
    ws["D5"] = "در حال / منتظر:"
    ws["E5"] = (
        f'=COUNTIF({status_range},"در حال انجام")+COUNTIF({status_range},"منتظر dev")'
    )
    ws["D6"] = "باقی‌مانده:"
    ws["E6"] = f'=COUNTIF({status_range},"باقی‌مانده")'

    ws["A8"] = "پیشرفت به تفکیک فاز"
    ws["A8"].font = Font(bold=True, size=12)
    phase_headers = ("فاز", "عنوان", "کل", "انجام‌شده", "درصد")
    for col, h in enumerate(phase_headers, start=1):
        ws.cell(row=9, column=col, value=h)
    style_header(ws, 9, len(phase_headers))

    phases = ["0", "1", "2", "3", "4", "5", "QA"]
    start_data = 10
    for i, ph in enumerate(phases):
        r = start_data + i
        ws.cell(row=r, column=1, value=ph)
        ws.cell(row=r, column=2, value=PHASE_LABELS.get(ph, ph))
        ws.cell(row=r, column=3, value=f'=COUNTIF({phase_range},"{ph}")')
        ws.cell(row=r, column=4, value=f'=COUNTIFS({phase_range},"{ph}",{status_range},"انجام شد")')
        ws.cell(row=r, column=5, value=f'=IF(C{r}=0,0,D{r}/C{r})')
        ws.cell(row=r, column=5).number_format = "0.0%"

    end_phase_row = start_data + len(phases) - 1

    ws["A18"] = "پیشرفت اولویت P0 / P1"
    ws["A18"].font = Font(bold=True, size=12)
    for col, h in enumerate(("اولویت", "کل", "انجام‌شده", "درصد"), start=1):
        ws.cell(row=19, column=col, value=h)
    style_header(ws, 19, 4)
    for i, pr in enumerate(("P0", "P1"), start=0):
        r = 20 + i
        ws.cell(row=r, column=1, value=pr)
        ws.cell(row=r, column=2, value=f'=COUNTIF({priority_range},"{pr}")')
        ws.cell(row=r, column=3, value=f'=COUNTIFS({priority_range},"{pr}",{status_range},"انجام شد")')
        ws.cell(row=r, column=4, value=f'=IF(B{r}=0,0,C{r}/B{r})')
        ws.cell(row=r, column=4).number_format = "0.0%"

    # Data bars on phase %
    ws.conditional_formatting.add(
        f"E{start_data}:E{end_phase_row}",
        DataBarRule(
            start_type="num",
            start_value=0,
            end_type="num",
            end_value=1,
            color="638EC6",
            showValue=True,
            minLength=None,
            maxLength=None,
        ),
    )

    chart = BarChart()
    chart.type = "col"
    chart.title = "درصد پیشرفت هر فاز"
    chart.y_axis.title = "درصد"
    chart.x_axis.title = "فاز"
    data = Reference(ws, min_col=5, min_row=start_data, max_row=end_phase_row)
    cats = Reference(ws, min_col=1, min_row=start_data, max_row=end_phase_row)
    chart.add_data(data, titles_from_data=False)
    chart.set_categories(cats)
    chart.height = 10
    chart.width = 18
    ws.add_chart(chart, "G8")

    ws.column_dimensions["A"].width = 8
    ws.column_dimensions["B"].width = 32
    ws.column_dimensions["C"].width = 6
    ws.column_dimensions["D"].width = 12
    ws.column_dimensions["E"].width = 10


def build_help_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("راهنمای استفاده")
    ws.sheet_view.rightToLeft = True
    lines = [
        "راهنمای داشبورد اکسل — چینی بازار",
        "",
        "۱) برگه «وظایف»: ستون «وضعیت» را از لیست انتخاب کنید.",
        "   • باقی‌مانده — هنوز شروع نشده",
        "   • در حال انجام — در دست اقدام",
        "   • انجام شد — فقط این وضعیت در درصد پیشرفت حساب می‌شود",
        "   • منتظر dev — مسدود تیم فنی",
        "   • لغو — از محاسبه درصد حذف می‌شود",
        "",
        "۲) برگه «داشبورد»: درصدها خودکار به‌روز می‌شوند.",
        "",
        "۳) لینک شاهد: URL صفحه، لینک تیکت، یا مسیر فایل گزارش.",
        "",
        "۴) برای اشتراک: فایل را در Google Drive آپلود کنید یا OneDrive — هر دو نفر همزمان کار کنید.",
        "",
        "۵) بازتولید از ریپو: python3 _generate_seo_dashboard_xlsx.py",
        "",
        "منبع وظایف: ممیزی-سئو-ایرادات.md + راهنمای-اجرای-گام-به-گام-اپراتور.md + month-01",
    ]
    for i, line in enumerate(lines, start=1):
        ws.cell(row=i, column=1, value=line)
    ws.column_dimensions["A"].width = 90
    if lines:
        ws["A1"].font = Font(bold=True, size=14)


def build_weekly_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("گزارش هفتگی")
    ws.sheet_view.rightToLeft = True
    headers = ("هفته (تاریخ)", "کارهای انجام‌شده", "کلیک GSC", "ایمپرشن", "۳ query برتر", "مسدودکننده", "برنامه هفته بعد")
    ws.append(headers)
    style_header(ws, 1, len(headers))
    for _ in range(12):
        ws.append(["", "", "", "", "", "", ""])
    widths = (14, 40, 10, 10, 24, 20, 30)
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def main() -> None:
    wb = Workbook()
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]
    build_tasks_sheet(wb)
    build_dashboard_sheet(wb)
    build_help_sheet(wb)
    build_weekly_sheet(wb)
    wb.save(OUTPUT)
    print(f"Wrote {OUTPUT} ({len(TASKS)} tasks)")


if __name__ == "__main__":
    main()