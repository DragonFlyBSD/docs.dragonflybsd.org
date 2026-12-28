---
status: new
---

# Virtualization

How to run virtual machines on DragonFly BSD, and how to run DragonFly BSD in a
virtual machine on another system.

[Virtual kernels](../user-guide/intro.md#virtual-kernels) are something else: they
run a DragonFly kernel as a normal program.

## Run virtual machines on DragonFly BSD

Two parts work together:

- **NVMM**, included in the system, lets virtual machines use the processor
  directly, at close to full speed.
- **QEMU**, installed as a package, provides the rest of the machine: disks,
  network and screen.

You need an AMD processor with SVM or an Intel processor with VT-x. Most
processors from the last ten years have it.

### 1. Turn on NVMM

As `root`, load it and check that it works:

```sh
kldload nvmm
nvmmctl identify
```

The second command should print a list of capabilities. If it shows an error, see
the reason:

```sh
dmesg | grep nvmm
```

`SVM disabled in BIOS` or `VMX disabled in BIOS` means that you have to turn on
virtualization in the firmware setup of the machine.

To load it at every boot:

``` { .sh title="/boot/loader.conf" }
nvmm_load="YES"
```

### 2. Prepare your user

Virtual machines don't need `root`. As `root`, install QEMU and add your user to
the `nvmm` group:

```sh
pkg install qemu
pw groupmod nvmm -m alice
```

Log out and in again. Run the rest of the commands as that user.

On a machine without a graphical desktop, install `qemu-nox11` instead, which is
smaller.

### 3. Install a guest

Create a disk. The file starts small and grows up to the size you give:

```sh
qemu-img create -f qcow2 vm.qcow2 50G
```

Start the machine from an installation image:

```sh
qemu-system-x86_64 -accel nvmm -smp 2 -m 4G \
  -drive file=vm.qcow2,format=qcow2,if=virtio \
  -nic user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:6022-:22 \
  -cdrom install.iso -boot d
```

| Option | Meaning |
|---|---|
| `-accel nvmm` | Use NVMM. Without it, the machine runs, but very slowly |
| `-smp 2 -m 4G` | Two processors and 4 GB of memory |
| `-drive` | The disk, as a VirtIO device |
| `-nic user` | A network that needs no setup, as a VirtIO device |
| `hostfwd` | Connects port 6022 of your machine to the SSH port of the guest |
| `-cdrom`, `-boot d` | Start from the installation image |

Linux and the BSDs have drivers for VirtIO. Windows needs them during the
installation; without them, use `if=ide` for the disk and `model=e1000` for the
network.

### 4. Use the guest

When the installation is finished, shut the guest down and start it again without
the last line:

```sh
qemu-system-x86_64 -accel nvmm -smp 2 -m 4G \
  -drive file=vm.qcow2,format=qcow2,if=virtio \
  -nic user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:6022-:22
```

If the guest runs an SSH server, log in from your machine:

```sh
ssh -p 6022 alice@127.0.0.1
```

The guest can reach the internet, but other machines can't reach the guest, and
`ping` may not work inside it. If you need more, see
[Put a guest on your network](#put-a-guest-on-your-network).

To list the virtual machines that are running, as `root`:

```sh
nvmmctl list
```

### Choose how to see the screen

| Option | Where the screen appears |
|---|---|
| None | In a window, on a graphical desktop |
| `-display curses` | In the terminal. Only for guests in text mode |
| `-vnc 127.0.0.1:1` | In a VNC viewer, at port 5901 |
| `-display none -daemonize` | Nowhere: the guest runs in the background |

VNC has no password by default, so keep the `127.0.0.1`. To see the screen from
another machine, connect through SSH and point the viewer at `127.0.0.1:5901`:

```sh
ssh -L 5901:127.0.0.1:5901 alice@myhost.example.org
```

### Put a guest on your network

With a bridge, the guest becomes one more machine on your local network, with its
own address. It needs a wired network card.

!!! warning

    Other machines on the network can then reach the guest. Set it up as
    carefully as a physical one.

1. As `root`, create a bridge that joins your network card, here `em0`, and a
   virtual one for the guest, `tap0`:

    ``` { .sh title="/etc/rc.conf" }
    cloned_interfaces="bridge0 tap0"
    ifconfig_bridge0="addm em0 addm tap0"
    ```

    If `cloned_interfaces` is already there, add the names to it.

2. Let the `nvmm` group use the virtual card:

    ``` { .text title="/etc/devfs.conf" }
    perm	tap0	root:nvmm	0660
    ```

    ``` { .sh title="/etc/sysctl.conf" }
    net.link.tap.user_open=1
    net.link.tap.up_on_open=1
    ```

3. Reboot.

4. As your user, start the guest with this line in place of the `-nic` one:

    ```sh
    -nic tap,ifname=tap0,script=no,downscript=no,model=virtio-net-pci,mac=52:54:00:00:00:01
    ```

The guest now gets its address from your network, like any other machine. For
each further guest, add another `tap` card and give it a different `mac`, because
two machines with the same one can't share a network.

### Limits

- Guests have to start in legacy BIOS mode, which is what QEMU does by default.
  UEFI firmware doesn't work with NVMM when it is set up in the usual way.
- QEMU from packages has no SPICE support. Use a window or VNC.
- DragonFly BSD 6.4 as a guest can corrupt the memory of its programs when several
  processors are busy, for example in a parallel build. Giving it a single
  processor, with `-smp 1`, should avoid it.

## Run DragonFly BSD in a virtual machine

DragonFly BSD works as a guest without extra drivers. Attach the
[ISO image](../user-guide/download.md) as a CD or DVD drive and follow the
[installation guide](../user-guide/install.md).

These settings work well:

| Setting | Choose | Name in DragonFly BSD |
|---|---|---|
| Disk | SATA (AHCI) | `da0` |
| | VirtIO | `vbd0` |
| Network card | Intel E1000 | `em0` |
| | VirtIO | `vtnet0` |
| | VMware VMXNET3 | `vmx0` |
| Memory | 4 GB, or more to build software | |

In the installer, choose the same boot mode as the virtual machine: legacy BIOS
or UEFI.

## More information

- Manual pages: [nvmm](https://man.dragonflybsd.org/?command=nvmm&section=4),
  [nvmmctl](https://man.dragonflybsd.org/?command=nvmmctl&section=8) and
  [tap](https://man.dragonflybsd.org/?command=tap&section=4).
- [NVMM guide](https://www.dragonflybsd.org/docs/docs/howtos/nvmm/) in the
  project wiki, with more kinds of network and the design of NVMM.
- [QEMU documentation](https://www.qemu.org/docs/master/system/index.html).
