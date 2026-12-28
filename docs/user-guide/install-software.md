---
status: new
---

# Installing software

Third-party software for DragonFly BSD comes from **DPorts**, a collection based
on the FreeBSD Ports Collection. You can use it in two ways:

- **Binary packages**, installed with `pkg`. This is the recommended way: it is
  fast and handles dependencies for you.
- **Building from source**, when you need build options that the package does not
  have, or when there is no package for your release.

`pkg` comes with the system. Run the commands on this page as `root`, unless
they only show information.

## Use packages

### Find a package

Search by name:

```sh
pkg search vim
```

To search the descriptions instead, in upper or lower case:

```sh
pkg search -iD "text editor"
```

### Install a package

```sh
pkg install vim
```

`pkg` shows what it is going to do and asks before doing it. If the shell does
not find a program you have just installed, run `rehash`.

Some packages print instructions after installing, such as which settings they
need. To read them again:

```sh
pkg info -D nginx
```

### See what is installed

| Command | Shows |
|---|---|
| `pkg info` | All installed packages |
| `pkg info vim` | Details of one package |
| `pkg info -l vim` | The files that belong to a package |
| `pkg which /usr/local/bin/vim` | The package a file belongs to |
| `pkg prime-list` | Only the packages you asked for, without dependencies |

### Remove a package

```sh
pkg delete vim
```

Then remove the dependencies that nothing needs any more:

```sh
pkg autoremove
```

Downloaded packages stay in a cache. To delete the outdated ones:

```sh
pkg clean
```

## Start a service

Installing a server does not start it. To start it now and every time the system
boots, enable it. For example, for nginx:

```sh
rcenable nginx
```

This adds `nginx_enable=YES` to `/etc/rc.conf` and starts the service.

| Command | Action |
|---|---|
| `rcstart nginx` | Start the service |
| `rcstop nginx` | Stop it |
| `rcrestart nginx` | Restart it |
| `rcstatus nginx` | Show whether it is running |
| `rcdisable nginx` | Stop it, and don't start it at boot |

The configuration files of installed software are under `/usr/local/etc`, not
`/etc`.

## Keep packages up to date

Upgrade all the installed packages:

```sh
pkg upgrade
```

!!! warning "Read the last plan before you accept"

    `pkg` finds some conflicts between packages only after downloading them. It
    then shows a new plan, which may **remove** packages that the first one did
    not mention. `pkg upgrade -n`, which only shows the plan, doesn't find these
    conflicts.

Before a large upgrade:

- Back up your databases with their own tools, such as `pg_dumpall` or
  `mysqldump`. A new major version may not read the old data files.
- Stop the services you depend on, and restart them afterwards.

To check the installed packages for known security problems:

```sh
pkg audit -F
```

## Choose a mirror

By default, packages come from the main server, in California. A mirror near you
may be faster.

The file `/usr/local/etc/pkg/repos/df-latest.conf` lists the mirrors. Don't edit
it. Create `/usr/local/etc/pkg/repos/local.conf` instead, which `pkg` reads after
it. Turn off the main server, called `Avalon`, and turn on another one by its
name in the list. For example, for the mirror in Denmark:

``` { .yaml title="/usr/local/etc/pkg/repos/local.conf" }
Avalon: { enabled: no }
Aalborg: { enabled: yes }
```

Then download the list of packages from the new mirror:

```sh
pkg update -f
```

Choose a mirror with an `https` address. The packages are not signed, so the
secure connection is what protects them on the way to you.

Mirrors can be a little behind the main server. The
[mirror status](https://pkg.dragonflybsd.org/mirrors) shows which ones are
online.

??? info "Choosing a mirror automatically"

    The project also runs a service that sends `pkg` to mirrors near you. To use
    it, put this in `local.conf`:

    ``` { .yaml title="/usr/local/etc/pkg/repos/local.conf" }
    Avalon: { enabled: no }
    AUTO: {
        url: "https://pkg.dragonflybsd.org/pkg/${ABI}/LATEST",
        mirror_type: "HTTP",
        enabled: yes
    }
    ```

    Some of the mirrors it chooses from use plain `http`.

## Build from source

Upgrade your packages first, so that they match the current DPorts as closely as
possible.

### Get DPorts

Download the collection to `/usr/dports`:

```sh
cd /usr
make dports-create-shallow
```

To update it later:

```sh
cd /usr
make dports-update
```

### Build one port

Ports are sorted by category. For example, Vim is in `editors/vim`:

```sh
cd /usr/dports/editors/vim
```

Choose the build options:

```sh
make config
```

Build and install it, then delete the temporary files:

```sh
make install clean
```

This also builds any missing dependencies, which can take a long time. To install
those as packages instead, run this before building:

```sh
make install-missing-packages
```

The next `pkg upgrade` may replace your build with the standard package. To
prevent that, lock it:

```sh
pkg lock vim
```

A locked package can block the upgrade of others. Before a large upgrade, run
`pkg unlock vim`, and build it again afterwards.

### Build several ports with dsynth

`dsynth` is part of the system. It builds ports in a clean environment, several
at a time, and creates packages from them. It suits larger jobs, and needs plenty
of memory and disk space.

1. Create its configuration, in `/etc/dsynth`:

    ```sh
    dsynth init
    ```

2. Create the directories it uses, and download DPorts into one of them:

    ```sh
    mkdir -p /build/synth
    cd /build/synth
    mkdir live_packages options distfiles build logs
    git clone --depth 1 git://mirror-master.dragonflybsd.org/dports.git
    ```

3. Build the ports you want. At the end, answer yes when it asks whether to
   rebuild the repository:

    ```sh
    dsynth build editors/vim www/nginx
    ```

4. Let `pkg` use the result. Add this to
   `/usr/local/etc/pkg/repos/local.conf`. The higher priority makes `pkg` prefer
   your packages to the official ones:

    ``` { .yaml title="/usr/local/etc/pkg/repos/local.conf" }
    Local: {
        url: "file:///build/synth/live_packages",
        priority: 10,
        enabled: yes
    }
    ```

5. Install them as usual:

    ```sh
    pkg install vim nginx
    ```

The number of parallel builds and the other settings are in
`/etc/dsynth/dsynth.ini`. See the
[dsynth manual page](https://man.dragonflybsd.org/?command=dsynth&section=1).

## If pkg stops working

`pkg` itself can break, for example when a library it needs changes. There is a
second copy that needs no libraries. Use it to reinstall `pkg`:

```sh
pkg-static install -f pkg
```

If that fails too, install `pkg` from scratch. This replaces `pkg.conf`, but
keeps your installed software:

```sh
cd /usr
make pkg-bootstrap-force
```

## More information

- Manual pages: [pkg](https://man.dragonflybsd.org/?command=pkg&section=8),
  [pkg.conf](https://man.dragonflybsd.org/?command=pkg.conf&section=5) and
  [rcrun](https://man.dragonflybsd.org/?command=rcrun&section=8), for the service
  commands.
- [Report a problem with a port](https://github.com/DragonFlyBSD/DPorts/issues).
- [Contribute to DPorts](https://www.dragonflybsd.org/docs/howtos/DPortsContributions/)
  (project wiki).
