import unittest
from unittest.mock import patch

with patch('boto3.Session'):
    from thumbnailgen import findBestThumbnailIdxService


class ThumbnailSelectionTest(unittest.TestCase):
    def test_skip_portrait_insert_before_wide_folios(self):
        # The cover slip and first three folios of W8LS16389, after two intro pages.
        images = [{'width': 2550, 'height': 3300}] * 2 + [
            {'width': 588, 'height': 876},
            {'width': 2550, 'height': 469},
            {'width': 2550, 'height': 469},
            {'width': 2550, 'height': 468},
        ]
        self.assertEqual(findBestThumbnailIdxService('I8LS16395', images, 2), 3)

    def test_keep_cover_without_consistent_folios(self):
        cover = {'width': 588, 'height': 876}
        wide = {'width': 2550, 'height': 469}
        for following in ([wide], [wide, wide], [wide, cover, wide],
                          [wide, {}, wide], [wide, {'width': 200, 'height': 0}, wide],
                          [dict(wide, size=1234), wide, wide]):
            with self.subTest(following=following):
                self.assertEqual(findBestThumbnailIdxService('I1234', [cover] + following, 0), 0)

    def test_keep_the_first_eligible_scan_and_femc_rules(self):
        images = [{'width': 2550, 'height': 469}] * 10
        images[0] = {'width': 588, 'height': 876, 'size': 1234}
        self.assertEqual(findBestThumbnailIdxService('I1234', images, 0), 1)
        self.assertEqual(findBestThumbnailIdxService('I1FEMC011178', images, 0), 8)
        self.assertEqual(findBestThumbnailIdxService('I1FEMC011178', images[:6], 0), 2)

    def test_stay_inside_the_search_window(self):
        cover = {'width': 588, 'height': 876}
        wide = {'width': 2550, 'height': 469}
        images = [wide] * 19 + [cover, wide, wide, wide]
        self.assertEqual(findBestThumbnailIdxService('I1234', images, 19), 19)
        self.assertEqual(findBestThumbnailIdxService('I1234', images, 20), -1)
