import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from qt.core import QCoreApplication, QEvent  # type: ignore

from ...advanced import PreparationWorker
from ...lib.conversion import extract_item
from ...lib.utils import log


class TestExtractionLogging(unittest.TestCase):
    def test_extraction_callback_does_not_replace_shared_outputs(self):
        app = QCoreApplication.instance() or QCoreApplication([])
        worker = PreparationWorker(None, None)
        messages = []
        worker.progress_detail.connect(messages.append)
        outputs = log.outputs

        with patch.object(log, 'outputs', outputs), TemporaryDirectory() as tmp:
            path = Path(tmp) / 'book.html'
            path.write_text('<html><body><p>Sample text</p></body></html>',
                            encoding='utf-8')
            elements = extract_item(
                str(path), 'html', 'utf-8', callback=worker.progress_detail.emit)
            self.assertTrue(elements)
            self.assertTrue(any(message.strip() for message in messages))
            message_count = len(messages)

            worker.deleteLater()
            app.sendPostedEvents(worker, QEvent.Type.DeferredDelete)
            log.error('Log after preparation worker deletion')

            self.assertIs(log.outputs, outputs)
            self.assertEqual(len(messages), message_count)
