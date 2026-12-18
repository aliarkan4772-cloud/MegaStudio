# -*- coding: utf-8 -*-
"""MegaStudio — از یک ایدهٔ ساده، یک پکیج کامل برند + محتوا + داستان.

ادغام سه ابزار:
  * BrandForge   → brand_module
  * PlotTwist    → story_module
  * ContentCraft → content_module
"""

from .orchestrator import MegaStudio, PLATFORM_CHOICES, PKG_VERSION, available_languages

__version__ = PKG_VERSION
__all__ = ["MegaStudio", "PLATFORM_CHOICES", "PKG_VERSION", "available_languages"]
