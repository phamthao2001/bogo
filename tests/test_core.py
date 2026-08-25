# -*- coding: utf-8 -*-
import unittest

from bogo.ime import display


class TelexOldStyle(unittest.TestCase):
    CASES = [
        # từ thông dụng
        ('tieengs', 'tiếng'),
        ('vieetj', 'việt'),
        ('VIEETJ', 'VIỆT'),
        ('Vieetj', 'Việt'),
        ('thuowng', 'thương'),
        ('tuwowng', 'tương'),
        ('dduowcj', 'được'),
        ('DDoong', 'Đông'),
        ('hoaf', 'hòa'),
        ('toans', 'toán'),
        ('khoer', 'khỏe'),
        ('thuys', 'thúy'),
        ('hoawcj', 'hoặc'),
        ('ngoawcj', 'ngoặc'),
        ('cuar', 'của'),
        ('cuwuf', 'cừu'),
        ('ruowuj', 'rượu'),
        ('nguowif', 'người'),
        ('khuyur', 'khuỷu'),
        ('gif', 'gì'),
        ('giaf', 'già'),
        ('quas', 'quá'),
        ('quawng', 'quăng'),
        ('nghieeng', 'nghiêng'),
        ('chuyeenj', 'chuyện'),
        ('muaw', 'mưa'),
        # bỏ dấu sau khi gõ hết vần
        ('thuongfw', 'thường'),
        # gõ bù tự do: dấu mũ sau phụ âm cuối
        ('vietje', 'việt'),
        ('vietej', 'việt'),
        ('viete', 'viêt'),
        ('tienge', 'tiêng'),
        ('tiengse', 'tiếng'),
        ('tienges', 'tiếng'),
        ('nene', 'nên'),
        ('nenes', 'nến'),
        ('canaf', 'cần'),
        ('hono', 'hôn'),
        ('dauda', 'đâu'),
        ('daud', 'đau'),
        ('daua', 'dâu'),
        ('caua', 'câu'),
        ('did', 'đi'),  # d gõ bù — trùng hành vi Unikey, kể cả với từ Anh 'did'
        # lan dấu móc: ư + o trơn -> ươ
        ('dduwocj', 'được'),
        ('duwocj', 'dược'),
        ('muwonj', 'mượn'),
        ('cuwoif', 'cười'),
        ('nguwoif', 'người'),
        ('tuwoi', 'tươi'),
        # dd, mũ, móc và gõ lặp để huỷ
        ('dd', 'đ'),
        ('ddd', 'dd'),
        ('aa', 'â'),
        ('aaa', 'aa'),
        ('w', 'ư'),
        ('ww', 'w'),
        ('uw', 'ư'),
        ('uww', 'uw'),
        ('cass', 'cas'),
        ('xooong', 'xoong'),
        # z xoá dấu thanh
        ('tieengsz', 'tiêng'),
        # từ không phải tiếng Việt -> trả lại phím gốc
        ('there', 'there'),
        ('these', 'these'),
        ('cheese', 'cheese'),
        ('dead', 'dead'),
        ('died', 'died'),
        ('windows', 'windows'),
        ('cash', 'cash'),
        ('look', 'look'),
        ('school', 'school'),
    ]

    def test_cases(self):
        for raw, expected in self.CASES:
            self.assertEqual(display(raw, 'telex', 'old'), expected,
                             'telex/old: %r' % raw)


class TelexNewStyle(unittest.TestCase):
    CASES = [
        ('hoaf', 'hoà'),
        ('khoer', 'khoẻ'),
        ('thuys', 'thuý'),
        ('toans', 'toán'),   # có phụ âm cuối: không đổi
        ('cuar', 'của'),     # 'ua' không thuộc nhóm oa/oe/uy
    ]

    def test_cases(self):
        for raw, expected in self.CASES:
            self.assertEqual(display(raw, 'telex', 'new'), expected,
                             'telex/new: %r' % raw)


class Vni(unittest.TestCase):
    CASES = [
        ('tie6ng1', 'tiếng'),
        ('viet65', 'việt'),
        ('d9u7o7ng2', 'đường'),
        ('du7o7ng', 'dương'),
        ('thu7o7ng', 'thương'),
        ('toan1', 'toán'),
        ('hoa2', 'hòa'),
        ('nga4', 'ngã'),
        ('ho3i', 'hỏi'),
        ('hoa22', 'hoa2'),   # gõ lặp số 2 -> huỷ dấu, chèn số
    ]

    def test_cases(self):
        for raw, expected in self.CASES:
            self.assertEqual(display(raw, 'vni', 'old'), expected,
                             'vni/old: %r' % raw)


if __name__ == '__main__':
    unittest.main()
