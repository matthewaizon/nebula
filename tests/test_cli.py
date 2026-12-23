# from msilib.schema import Billboard
import os
import shutil
import subprocess
import time

import pytest
from fabric import Connection as con

from nebula import pdu, uart

# must include -s


@pytest.fixture(autouse=True)
def test_downloader():
    if os.path.isdir("outs"):
        shutil.rmtree("outs")
    yield
    if os.path.isdir("outs"):
        shutil.rmtree("outs")


@pytest.mark.dependency()
def test_cli_help():
    c = con("localhost")
    o = c.local("nebula --help")
    s = "Usage: nebula [--core-opts] <subcommand> [--subcommand-opts] ..."
    assert s in o.stdout


def test_update_config():
    config = os.path.join(os.path.dirname(__file__), "nebula_config", "nebula.yaml")
    board = "zynq-zc702-adv7511-ad9361-fmcomms2-3"
    c = con("localhost")
    o = c.local(
        "nebula update-config board-config board-name --yamlfilename="
        + config
        + " --board-name="
        + board
    )
    s = "zynq-zc702-adv7511-ad9361-fmcomms2-3"
    assert s in o.stdout


def test_dl_bootfiles():
    config = os.path.join(os.path.dirname(__file__), "nebula_config", "nebula.yaml")
    cloudsmith_auth = os.environ.get("CLOUDSMITH_AUTH")
    if not cloudsmith_auth:
        pytest.skip("CLOUDSMITH_AUTH environment variable not set")
    board = "pluto"
    branch = "master"
    file = "firmware"
    source = "cloudsmith"
    c = con("localhost")
    cmd = (
        "nebula dl.bootfiles --board-name="
        + board
        + " --source="
        + source
        + " --cloudsmith-auth="
        + cloudsmith_auth
        + " --yamlfilename="
        + config
        + " --branch="
        + branch
        + " --filetype="
        + file
    )
    c.local(cmd)
    file = [_ for _ in os.listdir("outs") if _.endswith(".zip")]
    assert len(file) >= 1


def test_show_log():
    config = os.path.join(os.path.dirname(__file__), "nebula_config", "nebula.yaml")
    board = "zynq-zc702-adv7511-ad9361-fmcomms2-3"
    c = con("localhost")
    o = c.local(
        "nebula show-log update-config board-config board-name --yamlfilename="
        + config
        + " --board-name="
        + board
    )
    s = "INFO"
    assert s in o.stderr

# NO RUNNERS AVAILABLE WITH HARDWARE
# @pytest.mark.hardware
# @pytest.mark.parametrize(
#     "param",
#     [
#         {
#             "board": "eval-cn0511-rpiz",
#             "config": os.path.join(
#                 os.path.dirname(__file__), "nebula_config", "nebula-rpi.yaml"
#             ),
#         },
#     ],
# )
# def test_usbmux_backup_update_bootfiles(power_off_dut, param):
#     test_dir = os.path.dirname(__file__)
#     test_bk_dir = os.path.join(test_dir, "test-backup")

#     c = con("localhost")
#     o = c.local(
#         "nebula show-log usbsdmux.backup-bootfiles"
#         + f" --backup-loc {test_bk_dir}"
#         + " --backup-subfolder random"
#         + " --target-file config.txt"
#         + " --target-file bcm2711-rpi-4-b.dtb"
#         + " --target-file overlays/rpi-cn0575.dtbo"
#         + " --target-file kernel7l.img"
#         + " --yamlfilename="
#         + param["config"]
#         + " --board-name="
#         + param["board"]
#     )

#     assert o.return_code == 0
#     assert os.path.isfile(os.path.join(test_bk_dir, "random", "config.txt"))
#     assert os.path.isfile(os.path.join(test_bk_dir, "random", "bcm2711-rpi-4-b.dtb"))
#     assert os.path.isfile(os.path.join(test_bk_dir, "random", "rpi-cn0511.dtbo"))
#     assert os.path.isfile(os.path.join(test_bk_dir, "random", "kernel7l.img"))

#     o = c.local(
#         "nebula show-log usbsdmux.update-bootfiles"
#         + " --devicetree-overlay-config "
#         + os.path.join(test_bk_dir, "random", "config.txt")
#         + " --devicetree-filename "
#         + os.path.join(test_bk_dir, "random", "bcm2711-rpi-4-b.dtb")
#         + " --devicetree-overlay-filename "
#         + os.path.join(test_bk_dir, "random", "rpi-cn0511.dtbo")
#         + " --kernel-filename "
#         + os.path.join(test_bk_dir, "random", "kernel7l.img")
#         + " --no-update-dt"
#         + " --mux-mode dut"
#         + " --yamlfilename="
#         + param["config"]
#         + " --board-name="
#         + param["board"]
#     )
#     assert o.return_code == 0


# @pytest.mark.hardware
# @pytest.mark.parametrize(
#     "param",
#     [
#         {
#             "board": "eval-cn0511-rpiz",
#             "config": os.path.join(
#                 os.path.dirname(__file__), "nebula_config", "nebula-rpi.yaml"
#             ),
#             "kernel_version": "6.12.77-v7l+",
#         },
#     ],
# )
# def test_usbmux_backup_update_modules(power_off_dut, param):
#     test_dir = os.path.dirname(__file__)
#     test_bk_dir = os.path.join(test_dir, "test-backup")
#     modules_path = os.path.join("lib", "modules", param["kernel_version"])

#     c = con("localhost")
#     o = c.local(
#         "nebula show-log usbsdmux.backup-bootfiles"
#         + " --partition root"
#         + f" --backup-loc {test_bk_dir}"
#         + " --backup-subfolder random"
#         + f" --target-file {modules_path}"
#         + " --yamlfilename="
#         + param["config"]
#         + " --board-name="
#         + param["board"]
#     )
#     assert o.return_code == 0
#     assert os.path.isdir(os.path.join(test_bk_dir, "random", param["kernel_version"]))
#     o = c.local(
#         "nebula show-log usbsdmux.update-modules"
#         + " --module-loc "
#         + os.path.join(test_bk_dir, "random", param["kernel_version"])
#         + " --mux-mode off"
#         + " --yamlfilename="
#         + param["config"]
#         + " --board-name="
#         + "eval-cn0511-rpiz"
#     )
#     assert o.return_code == 0





@pytest.mark.parametrize(
    "field",
    [
        "built_projects",
        "BRANCH",
        "PR_ID",
        "TIMESTAMP",
        "DIRECTION",
        '"Triggered by"',
        '"COMMIT SHA"',
        "COMMIT_DATE",
    ],
)
def test_download_info_txt(field):
    cloudsmith_auth = os.environ.get("CLOUDSMITH_AUTH")
    cmd = f"nebula dl.info-txt --source=cloudsmith --cloudsmith-auth={cloudsmith_auth}"
    if field:
        cmd = cmd + f" --field {field}"

    c = con("localhost")
    o = c.local(cmd)
    assert o.return_code == 0
    assert os.path.exists("info.txt")
    os.remove("info.txt")
