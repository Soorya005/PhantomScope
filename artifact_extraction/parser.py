class VMCoreParser:

    @staticmethod
    def _extract_value(line):
        # Volatility prints VMCOREINFO entries as "KEY=VALUE"; tolerate
        # whitespace-separated "KEY VALUE" rows as well.
        if "=" in line:
            return line.split("=", 1)[1].strip()
        return line.split()[-1]

    @staticmethod
    def parse(vmcore_text):
        result = {}

        for line in vmcore_text.splitlines():

            if "OSRELEASE" in line:
                result["kernel_version"] = VMCoreParser._extract_value(line)

            elif "BUILD-ID" in line:
                result["build_id"] = VMCoreParser._extract_value(line)

            elif "PAGESIZE" in line:
                result["page_size"] = VMCoreParser._extract_value(line)

            elif "KERNELOFFSET" in line:
                result["kernel_offset"] = VMCoreParser._extract_value(line)

        return result
