"""Cảnh báo ảnh lạ (ngoài phân bố dữ liệu huấn luyện) – đặc tả specs/002-ood-warning."""
COLOR_FRAC_MAX = 0.20
FLAT_STD_MIN = 4.0


def input_check(gray, color_frac=0.0):
    raise NotImplementedError


def ledoit_wolf(X):
    raise NotImplementedError


def fit_reference(F, source=""):
    raise NotImplementedError


def save_reference(path, ref):
    raise NotImplementedError


def read_reference(path, dim=None):
    raise NotImplementedError


def load_reference(model_id):
    raise NotImplementedError


def assess(model_id, feat, gray, color_frac=0.0):
    raise NotImplementedError
