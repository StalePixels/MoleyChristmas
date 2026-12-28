# banks.mk: written by sp.py. Do not edit it by hand; run sp.py to change it.

# The bank rules use the file list code of the Makefile that sp.py new writes.
ifndef sp_lst_srcs
$(error banks.mk needs the Makefile of framework 0.2.0 or later. Run tools/sp_upgrade.py of the framework in this folder)
endif

SP_TYPE := nex
SP_LIB := lib/gitinit2gameshit
SP_BANK_NAMES := 
SP_PAGE_NAMES := boot disk front view rules
SP_PAGE_boot := 40
SP_PAGE_disk := 41
SP_PAGE_front := 24
SP_PAGE_view := 25
SP_PAGE_rules := 26

# Each page is linked at 0xC000, where sp_far8 runs it.
SP_PRAGMAS := -pragma-define:CRT_ORG_BANK_12_L=0xC000 -pragma-define:CRT_ORG_BANK_12_H=0xC000 -pragma-define:CRT_ORG_BANK_13_L=0xC000 -pragma-define:CRT_ORG_BANK_20_L=0xC000 -pragma-define:CRT_ORG_BANK_20_H=0xC000

# Output settings for the bank rules; the Makefile sets them (make V=1 prints full commands).
Q ?= @
SAY ?= @echo

# Data files placed by sp.py asset add: a change to one compiles its list again.
SP_ASSETS_main := 
SP_ASSETS_boot := 
SP_ASSETS_disk := 
SP_ASSETS_front := 
SP_ASSETS_view := 
SP_ASSETS_rules := 

# A bank is compiled only when its list has a file that main memory does not.
# SP_SRCS_NAME is set in the Makefile, after it includes banks.mk.
SP_BANK_OBJS =

# Page boot: 8K page 40 (first half of 16K bank 20), at 0xC000 to 0xDFFF when mapped.
SP_BANK_OBJS += $(if $(strip $(SP_SRCS_boot)),$(TMP_DIR)/page_boot.o)
$(TMP_DIR)/page_boot.o: $(call sp_lst_files,src/boot/boot.lst) $(SP_ASSETS_boot) $(DEPS) | dirs
	$(SAY) "  CC    page boot (src/boot/boot.lst)"
	$(Q)$(CC) $(CFLAGS) -c \
		--codesegBANK_20_L --constsegBANK_20_L \
		--datasegBANK_20_L --bsssegBANK_20_L \
		$(SP_SRCS_boot) -o$@

# Page disk: 8K page 41 (second half of 16K bank 20), at 0xC000 to 0xDFFF when mapped.
SP_BANK_OBJS += $(if $(strip $(SP_SRCS_disk)),$(TMP_DIR)/page_disk.o)
$(TMP_DIR)/page_disk.o: $(call sp_lst_files,src/disk/disk.lst) $(SP_ASSETS_disk) $(DEPS) | dirs
	$(SAY) "  CC    page disk (src/disk/disk.lst)"
	$(Q)$(CC) $(CFLAGS) -c \
		--codesegBANK_20_H --constsegBANK_20_H \
		--datasegBANK_20_H --bsssegBANK_20_H \
		$(SP_SRCS_disk) -o$@

# Page front: 8K page 24 (first half of 16K bank 12), at 0xC000 to 0xDFFF when mapped.
SP_BANK_OBJS += $(if $(strip $(SP_SRCS_front)),$(TMP_DIR)/page_front.o)
$(TMP_DIR)/page_front.o: $(call sp_lst_files,src/front/front.lst) $(SP_ASSETS_front) $(DEPS) | dirs
	$(SAY) "  CC    page front (src/front/front.lst)"
	$(Q)$(CC) $(CFLAGS) -c \
		--codesegBANK_12_L --constsegBANK_12_L \
		--datasegBANK_12_L --bsssegBANK_12_L \
		$(SP_SRCS_front) -o$@

# Page view: 8K page 25 (second half of 16K bank 12), at 0xC000 to 0xDFFF when mapped.
SP_BANK_OBJS += $(if $(strip $(SP_SRCS_view)),$(TMP_DIR)/page_view.o)
$(TMP_DIR)/page_view.o: $(call sp_lst_files,src/view/view.lst) $(SP_ASSETS_view) $(DEPS) | dirs
	$(SAY) "  CC    page view (src/view/view.lst)"
	$(Q)$(CC) $(CFLAGS) -c \
		--codesegBANK_12_H --constsegBANK_12_H \
		--datasegBANK_12_H --bsssegBANK_12_H \
		$(SP_SRCS_view) -o$@

# Page rules: 8K page 26 (first half of 16K bank 13), at 0xC000 to 0xDFFF when mapped.
SP_BANK_OBJS += $(if $(strip $(SP_SRCS_rules)),$(TMP_DIR)/page_rules.o)
$(TMP_DIR)/page_rules.o: $(call sp_lst_files,src/rules/rules.lst) $(SP_ASSETS_rules) $(DEPS) | dirs
	$(SAY) "  CC    page rules (src/rules/rules.lst)"
	$(Q)$(CC) $(CFLAGS) -c \
		--codesegBANK_13_L --constsegBANK_13_L \
		--datasegBANK_13_L --bsssegBANK_13_L \
		$(SP_SRCS_rules) -o$@
