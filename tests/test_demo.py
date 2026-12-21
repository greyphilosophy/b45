"""Exercise the playground's actual inline JavaScript with Node.js."""

import json
import shutil
import subprocess
from itertools import product
from pathlib import Path

import pytest

from b45 import encode


@pytest.mark.skipif(not shutil.which("node"), reason="demo tests require Node.js")
def test_playground_matches_python():
    html = (Path(__file__).parents[1] / "docs" / "demo.html").read_text(encoding="utf-8")
    script = html.split("<script>", 1)[1].split("</script>", 1)[0]
    # The UI registers listeners and encodes the initial textarea on load.
    setup = """
    const document = { querySelector: () => ({ value: '', addEventListener() {} }) };
    """
    checks = """
    const assert = require('node:assert/strict');
    const cases = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
    for (const [text, expected] of cases) {
      assert.equal(encode(text), expected);
      assert.equal(decode(expected), text);
    }
    for (const invalid of ['%C3%%', '%20%', '%20%A', '%20%%%', '%FF']) {
      assert.throws(() => decode(invalid));
    }
    """
    texts = ["".join(pair) for pair in product(map(chr, range(128)), repeat=2)]
    texts.extend(["a,,b", ",,,", ",,:", ":,,", ",,%", "é%", "é%😀", "\ufeff", "a\ufeffb"])
    subprocess.run(
        ["node", "-e", setup + script + checks],
        input=json.dumps([(text, encode(text)) for text in texts]),
        text=True,
        check=True,
    )
