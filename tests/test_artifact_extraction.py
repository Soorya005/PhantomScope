import unittest

from artifact_extraction.parser import VMCoreParser


SAMPLE_VMCOREINFO = """OSRELEASE=6.1.0-18-amd64
BUILD-ID=9f8e7d6c5b4a3210
PAGESIZE=4096
KERNELOFFSET=1a2b3c4d5e6f
"""


class TestVMCoreParser(unittest.TestCase):

    def test_parses_all_fields(self):
        result = VMCoreParser.parse(SAMPLE_VMCOREINFO)

        self.assertEqual(result["kernel_version"], "6.1.0-18-amd64")
        self.assertEqual(result["build_id"], "9f8e7d6c5b4a3210")
        self.assertEqual(result["page_size"], "4096")
        self.assertEqual(result["kernel_offset"], "1a2b3c4d5e6f")

    def test_ignores_unrelated_lines(self):
        text = "NUMBER(phys_base)=1\n" + SAMPLE_VMCOREINFO + "SYMBOL(init_uts_ns)=ffffffff\n"
        result = VMCoreParser.parse(text)

        self.assertEqual(set(result), {
            "kernel_version",
            "build_id",
            "page_size",
            "kernel_offset",
        })

    def test_returns_only_present_fields(self):
        result = VMCoreParser.parse("OSRELEASE=6.1.0-18-amd64\n")

        self.assertEqual(result, {"kernel_version": "6.1.0-18-amd64"})

    def test_empty_input_returns_empty_dict(self):
        self.assertEqual(VMCoreParser.parse(""), {})


if __name__ == "__main__":
    unittest.main()
