"""Cấu hình chung: danh mục mã, nguồn tin uy tín, giới hạn."""

STOCKS = {
    "ICG": '"Xây dựng Sông Hồng" OR "cổ phiếu ICG" OR "HNX: ICG" OR Incomex',
    "DBC": 'Dabaco OR "cổ phiếu DBC"',
    "FPT": '"cổ phiếu FPT" OR "Tập đoàn FPT" OR "HoSE: FPT"',
}
TRUSTED = ["hnx.vn", "hsx.vn", "ssc.gov.vn", "vsd.vn", "incomex.com.vn", "dabaco.com.vn", "fpt.com",
           "cafef.vn", "vietstock.vn", "vneconomy.vn", "vnexpress.net", "tinnhanhchungkhoan.vn",
           "baodautu.vn", "vietnambiz.vn", "tuoitre.vn", "thanhnien.vn", "nhandan.vn",
           "baochinhphu.vn", "baophapluat.vn"]
MAX_AGE_DAYS, MAX_PER_RUN = 3, 20
RETRIES, PAUSE_BETWEEN_STOCKS = 4, 5   # thử lại khi Google chặn tạm (429/503); nghỉ giữa các mã (giây)
