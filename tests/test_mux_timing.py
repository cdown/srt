from __future__ import unicode_literals

from datetime import timedelta
import os
import subprocess
import sys

import pytest
import srt


@pytest.mark.parametrize(
    "options, delay_ms",
    [
        ([], 0),
        (["--no-time-matching"], 250),
        (["-t"], 250),
        (["-t", "--no-time-matching"], 250),
        (["--ms", "0"], 250),
    ],
)
def test_mux_time_matching(tmpdir, options, delay_ms):
    first = tmpdir.join("first.srt")
    second = tmpdir.join("second.srt")
    first.write("1\n00:00:01,000 --> 00:00:02,000\nOne\n\n")
    second.write("1\n00:00:01,250 --> 00:00:02,250\nTwo\n\n")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cmd = [sys.executable, os.path.join(root, "srt_tools", "srt-mux")]
    cmd += options + ["-i", str(first), "-i", str(second)]
    env = dict(os.environ, PYTHONPATH=root)
    result = subprocess.check_output(cmd, env=env).decode("utf-8")
    one, two = list(srt.parse(result))
    delta = timedelta(milliseconds=delay_ms)
    assert two.start - one.start == delta
    assert two.end - one.end == delta
