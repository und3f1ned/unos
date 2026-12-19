---
status: accepted
date: 2026-12-19
area: deploy
decided-by: owner
---

# ADR-0524: A Coral Edge TPU on PCIe gets its driver from install.sh through DKMS, with UNOS's change for kernels from 6.12 on

## Context

Frigate of the App Store (privileged, 0.18.2) detects objects on a Google Coral Edge TPU on PCIe,
mini PCIe or M.2 (PCI id `1ac1:089a`), through `/dev/apex_N`, which needs Google's kernel modules
`gasket` and `apex`: no Debian or Ubuntu kernel has them. The Coral apt repository's
`gasket-dkms` 1.0-18 fails to build from kernel 6.12 on, which removed `no_llseek`, and 6.13 takes
the namespace of `MODULE_IMPORT_NS` as a string; Google's source has had no commit since
2024-04-25. On the owner's GA-N3160TN (Debian 13, kernel 6.12.122) that source with the change
below, built through DKMS, gave `/dev/apex_0` with the status ALIVE after reboots, and Frigate
detected on it in 16 to 19 ms. On 2026-12-19 the owner decided that `install.sh` installs the
driver. ADR-0413 keeps its package list to what UNOS runs.

## Decision

- **When.** `install_coral_driver` of `deploy/install.sh`, after `configure_spacemit_k1`, acts on
  a host where a PCI function `1ac1:089a` has no driver bound (sysfs), and only once
  `modprobe apex` has not bound one: it does nothing on a host without a Coral, and a second run,
  which finds the driver bound, changes nothing. A Coral bound to another driver (`vfio-pci` for a
  virtual machine) counts as having one.
- **Packages,** with `--no-install-recommends` (dkms recommends sudo and fakeroot): `dkms`, `gcc`,
  and for each installed `linux-image-<x>` package the headers `linux-headers-<x>` in the image's
  version, where the package sources have them: those of each kernel, also of an update that
  waits for its reboot, and of the meta packages (`linux-image-amd64` or `-arm64` on Debian,
  `linux-image-generic` on Ubuntu), whose headers meta package brings the headers of each kernel
  update, for which DKMS's kernel hooks build the driver. The image's version keeps Armbian's
  headers (`linux-headers-current-<family>`, without the kernel's version in the name) at a held
  image's kernel, and a backports kernel's from backports. A running kernel without headers (a
  vendor's, or an old one whose headers left the archive) gets a warning to install them and run
  `install.sh` again.
- **Source.** GitHub's archive of Google's gasket-driver at commit
  `5815ee3908a46a415aac616ac7b9aedcb98a504c` (2024-04-25, the last upstream one), checked against
  its SHA-256 `90cb41d10df702ec63b86968e1e7123abef6df1fdef5e7e2138d57618efbffde` before use, with
  UNOS's change, a patch in `install.sh` applied with `patch` (a dependency of dkms): no
  `.llseek = no_llseek,` in `src/gasket_core.c`, and in `src/gasket_page_table.c`
  `MODULE_IMPORT_NS("DMA_BUF")` from 6.13 on and `MODULE_IMPORT_NS(DMA_BUF)` before. Its `src/`
  becomes `/usr/src/gasket-1.0-unos1` with UNOS's `dkms.conf`: the modules `gasket` and `apex`,
  `AUTOINSTALL`, and no `REMAKE_INITRD`: udev loads `apex` by its PCI alias once the root file
  system is up, so a new initramfs at each build would only write to the system disk (ADR-0214).
  The same change as feranick/gasket-driver 1.0-18.4.
- **Build and load.** `dkms add gasket/1.0-unos1`, then `dkms install` for each kernel under
  `/lib/modules` that has its headers, then `modprobe apex`. A change of the source, the patch or
  `dkms.conf` takes a new version: a host keeps the version it has built. No udev rule and no group (Coral's
  package adds a group `apex`): `/dev/apex_N` is root's, which the privileged Frigate opens.
- **Secure Boot** (the EFI variable `SecureBoot` is 1): DKMS signs the modules with its key
  (`/var/lib/dkms/mok.key` on Debian), which the kernel trusts only once its certificate is
  enrolled as a MOK. When `apex` then does not load, the warning names
  `mokutil --import /var/lib/dkms/mok.pub` (Ubuntu's `/var/lib/shim-signed/mok/MOK.der` where it
  exists) and the MOK Manager's console step at the next boot.
- **Not fatal.** A download, a checksum, a build or a load that fails, missing headers and Coral's
  `gasket-dkms` package in any state but removed (it must go first: from 6.12 on its failed
  postinst leaves it half-configured, which apt would retry at each install) are warnings that the
  end of the installation repeats: UNOS runs without the Coral, and `install.sh` run again tries
  again. A failed build for a kernel other than the running one names its `dkms install`.
- **uninstall.sh keeps the driver,** as it keeps the K1's rule and hook (ADR-0514): it belongs to
  the host and the apps' data stays. Its completion names `dkms remove gasket/1.0-unos1 --all`
  and `rm -rf /usr/src/gasket-1.0-unos1`. No package is removed (ADR-0413).
- **No AVX.** UNOS changes nothing for x86 CPUs without AVX: `docs/INSTALL.md` says what Frigate
  0.18.2 does there (detection on a Coral, face recognition and LPR run; semantic search and
  custom classification need AVX, through TensorFlow, so they stay off). A USB Coral needs no
  host driver.

Tests: `supervisor/tests/test_deploy_scripts.py` (`TestCoralDriver`, with fakes of apt, dpkg,
dkms, modprobe and sysfs; `TestUninstallScript` for the completion).

## Consequences

- Why the exception to ADR-0413 is right: the packages come only on a host with a Coral that
  has no driver, which is hardware the user fitted for an App Store app, and no package of the
  distributions or of Coral's repository gives a working driver on current kernels; building a
  patched source by hand is beyond a NAS's user. They add a compiler and the kernel's headers,
  a few hundred MB on a host without them, and assemble or start nothing.
- Each kernel update builds the driver on the host, and a kernel whose headers are missing boots
  without it until they are installed.
- The source depends on GitHub's archive of a commit staying the same: a changed archive fails
  the checksum, and the Coral stays without its driver until a new ADR pins another source.
- Checked only on Debian 13 amd64 with Secure Boot off; Ubuntu, ARM64 boards, Armbian's headers
  and the MOK enrolment are untested.

## Considered options

- Coral's apt repository: its `gasket-dkms` 1.0-18 does not build from 6.12 on.
- The source in the repository: `install.sh` runs before it has a checkout of UNOS, and only a
  release would carry it.
- `git fetch` of the commit: as sound, but an archive with its checksum needs only curl and keeps
  the check in one line of the script.
- The headers meta package only of the image that depends on the running kernel's: it misses a
  kernel update that waits for its reboot, and takes a backports kernel's meta from the main
  archive.
- Documentation only: the owner wants the Coral to work after `install.sh`.
