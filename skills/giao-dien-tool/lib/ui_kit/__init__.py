# -*- coding: utf-8 -*-
"""ui_kit: bộ giao diện WPF dùng chung cho các tool pyRevit (IronPython 2.7).

Chép cả thư mục ui_kit vào <ten>.extension/lib/ rồi import trong script.py:

    from ui_kit import styles, window, forms
    from ui_kit.lang import L

Xem SKILL.md của skill giao-dien-tool để biết quy tắc giao diện.
"""
import clr

clr.AddReference('PresentationFramework')
clr.AddReference('PresentationCore')
clr.AddReference('WindowsBase')
clr.AddReference('System.Xaml')

__version__ = '1.0.0'
