# Get from an unprepared computer to the first Orca conversation

Read this guide for desktop and mobile pairing or for a Linux server that lacks a working Orca runtime. Use only the route the researcher needs. Lead with the [environment proposal](environments.md#recommend-a-route), then give the next connected actions in the conversation. Check current official instructions, the selected host and installed versions. Treat a documented capability as distinct from a working connection.

## Personal computer to iPad or phone

1. **On the execution computer**, open the official Orca **Install** page and select that computer's platform. In Windows, open the downloaded Windows installer from **Downloads**, finish the installer and open Orca from **Start**. On a Mac, open the downloaded disk image, put Orca in **Applications** and open it there. Use the vendor's current instructions for the package the user actually received. On Linux desktop, pick the official package for the distribution and CPU. Expect the Orca window on this computer. Use a supported version and arrange Codex or Claude Code on this same computer only where missing. For desktop-only use, proceed to the protected conversation there. Keep the computer awake and Orca running if it will serve mobile. [Orca downloads](https://orca.dev/docs/install)
2. **On that computer**, open **Settings → Mobile** when shown or the mobile pairing flow from the account or status menu. Create a mobile offer for the intended device. On a supported desktop, Orca recommends Relay for pairing if available and approved; it requires Orca sign-in. A trusted local network is sufficient where direct pairing works. Do not weaken a firewall to make an untrusted network work. [Orca Mobile pairing](https://orca.dev/docs/mobile#pairing)
3. **On the iPad or phone**, open Orca, choose **Pair**, and use the official code or deep link. The device should show the prepared computer's name. A phone connected to another computer cannot create a pairing on behalf of a host. After pairing, follow [the protected conversation steps](#reach-the-protected-conversation).

## Open the existing server

For AWS, ask only if it is unknown whether an instance exists. In the researcher's **browser**, open **AWS Console → EC2 → Instances**, use the selected region, select the existing instance and use **Connect**. Prefer an authorized working route. **Session Manager** opens a browser terminal without opening inbound SSH when the instance and account are configured for it. **EC2 Instance Connect** opens a browser terminal when its instance software, network and AWS permissions are in place. Ask for the button or error text if the expected control is unavailable. Preserve existing permissions and network settings. For a managed or non-AWS host, use the owner's authorized access route. [AWS Session Manager](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-with-systems-manager-session-manager.html) · [EC2 Instance Connect prerequisites](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-connect-prerequisites.html)

The expected result is a text prompt on the selected Linux computer. Explain that this is a temporary way to prepare the computer, before there is a working Orca conversation. SSH is a secure way to reach that prompt. A private key proves who holds access and stays with its owner. Use the normal Linux account for Orca and agents. Session Manager can open as `ssm-user` unless AWS has an approved Run As account. Before putting tools or logins under the home folder, verify the account with `whoami`. If the intended account is different, use the approved connection as that user. Where the owner explicitly authorizes a switch, the AI can give the exact command for the confirmed account (for example `sudo -iu ubuntu` when `ubuntu` is that account). The agents themselves run without administrator rights. If the assistant already has approved execution, it checks the OS, CPU, account, tools and existing runtime itself. A missing `orca-ide` on `PATH` does not prove there is no service or installation at another path. [AWS Session Manager Run As](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-preferences-run-as.html)

## Prepare a new AWS server

AWS rents a computer that keeps running while the iPad is off. Use this route when it serves the stated need and an appropriate server is absent. The researcher's organization may require an approved AWS account or host for research data. The AI prepares the cost estimate from known region, instance, planned hours, storage, snapshots, address, traffic and applicable provider costs. If a missing fact changes the estimate, ask only that fact and present a conditional comparison if possible. The researcher decides whether the resulting budget and account are acceptable. Keep the actual launch approval separate from product development, permissions, services and provider fees. Check [AWS Pricing Calculator](https://calculator.aws/) and [current EC2 pricing](https://aws.amazon.com/ec2/pricing/on-demand/). Do not assume credits or a free tier.

On the **iPad browser**, have the researcher sign in to the approved AWS console account. Open **EC2 → Instances → Launch instances**, and walk through the fields together. Confirm the final selection before **Launch instance**.

| Console field | What the AI helps choose |
| --- | --- |
| Region and name | Use the approved region for the project and a name the researcher will recognize under **Instances**. |
| Application and OS Images | Use an approved vendor Linux image, for example Ubuntu Server 24.04 LTS, with the architecture of the chosen instance and a supported connection route. |
| Instance type | CPU determines how much work can run and RAM holds work in progress. For two lightweight editing and testing sessions, 2 virtual CPUs and 4 GiB RAM, such as a supported `t3.medium`, are a starting estimate, not a minimum or benchmark. Heavy builds and analysis may need more. Check T3 burst mode, price and extra credit charges. |
| Key pair and Network settings | Match the authorized connection. Keep any SSH private key in approved storage. Prefer a working private or managed route. Browser EC2 Instance Connect over a public IP requires access from the service's regional prefix list for SSH, rather than SSH from every address. If the account uses a private connection or Session Manager, verify its prerequisites instead. Never open Orca's management port to the internet. |
| Configure storage and Summary | Choose persistent disk space for the code, tools and approved data. Review selected access, storage and estimate before the user launches. |

After launch, **Instances** should show the named machine running. Use its **Connect** action as above. Confirm the ordinary Linux login and get the initial setup ready. Explain how to stop an unused instance from the console after saving work. A stopped instance can still incur storage, snapshot or address charges. Termination can delete disks or work depending on configuration and requires a separate decision. [AWS launch console walkthrough](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/tutorial-launch-my-first-ec2-instance.html) · [T3 instance types](https://aws.amazon.com/ec2/instance-types/t3/) · [Stop and start an instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html)

## Install Orca on a headless Linux server

Headless means the server has no desktop window. Get the approved stable Linux server-only archive for its CPU from [Orca releases](https://github.com/stablyai/orca/releases). It contains the Orca runtime and its Linux CLI, `orca-ide`, which is distinct from GNOME's screen reader `orca`. Inside a verified Orca terminal, `orca` may be Orca's own shim. Check the binary path, its version, `serve --help` and `pair --help` on that host. The documented server-only build needs glibc 2.28 or later and omits desktop browser panes, dictation and the paired web client. Check the actual iPad surface before promising a feature.

**On the Linux server terminal**, after install consent, the following block downloads one verified stable archive, checks it and installs it into the current user's folder without administrator rights. Before giving it to a user, set the version to the verified release for their host. The pinned example was checked against the vendor release metadata. Reuse a working install instead of running this block again.

```sh
(
  set -eu
  orca_release=v1.4.306
  case "$(uname -m)" in
    x86_64) orca_arch=x64 ;;
    aarch64|arm64) orca_arch=arm64 ;;
    *) printf '%s\n' 'This server CPU needs a different Orca package.' >&2; exit 1 ;;
  esac
  orca_target="$HOME/.local/opt/orca-server"
  if test -e "$orca_target"; then
    printf '%s\n' 'An Orca server folder already exists; check it before installing again.' >&2
    exit 1
  fi
  orca_download="$(mktemp -d)"
  cd "$orca_download"
  orca_archive="orca-server-linux-$orca_arch.tar.gz"
  orca_release_url="https://github.com/stablyai/orca/releases/download/$orca_release"
  curl -fsSLO "$orca_release_url/$orca_archive"
  curl -fsSLO "$orca_release_url/orca-server-sha256sums.txt"
  sha256sum --check --ignore-missing orca-server-sha256sums.txt
  mkdir -p "$orca_target"
  tar -xzf "$orca_archive" -C "$orca_target" --strip-components=1
  "$orca_target/bin/orca-ide" --version
)
```

Expect the archive check to pass and a version to print. On Ubuntu or Debian reuse `curl`, Git, Python and the other tools that are already available. If the host lacks a prerequisite such as Git, explain the minimal OS package change and obtain approval before showing the platform's exact install command. Install [Codex CLI](https://learn.chatgpt.com/docs/codex/cli) and [Claude Code](https://code.claude.com/docs/en/setup) on this same host if absent. Reuse a working account for each provider. A browser ChatGPT or Claude session on the iPad does not sign the server in. For supported headless managed accounts, the running host can use `orca-ide account add --agent codex` or `orca-ide account add --agent claude`. Use the official provider sign-in or device flow on the browser when prompted. Register or change host-wide accounts only with approval. Once one approved AI execution route works, let it check and finish the remaining steps. [Orca headless package and managed accounts](https://orca.dev/docs/remote-servers)

## Pair the iPad to the server

Use only one running Orca runtime for this profile. If Orca already runs, use the same ordinary account and create a mobile offer in that runtime. Do not restart it simply to get a code. Keep offers, including QR images, off the AI conversation. When the terminal and Orca app are on the same iPad, use the link privately on that iPad instead of telling the user to scan its own screen.

If the iPad is the only screen and a browser terminal may disconnect while the user changes apps, verify a host process that outlives that browser session before promising a persistent connection. Reuse an existing service or trusted terminal session such as an already installed `tmux` when host policy allows it. For Relay, the fresh start command below can be run in an approved existing `tmux` session or via the authorized per-user service described below, preserving its local-only bind. For private direct access, preserve the verified private interface. If neither is available, the foreground path is a temporary connection test. Reopening the browser and checking the host is safer than assuming the runtime stopped or widening access. Do not change AWS session timeout or install a background service without consent. [AWS Session Manager idle behavior](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-preferences-timeout.html)

### Orca Relay

Prefer this when the installed build supports it, Orca sign-in is available and permitted, and the server can reach the relay. It relays the connection so Tailscale and inbound Orca ports are unnecessary. For a **fresh** server on the install path above, run the first line on the Linux server and keep it running. In a second authorized terminal on the same server, run the next two commands separately. The first opens the official browser sign-in when needed; the second generates the mobile offer. Reuse an already running local server or service.

```sh
"$HOME/.local/opt/orca-server/bin/orca-ide" serve --bind 127.0.0.1 --refuse-public --no-pairing
```

```sh
"$HOME/.local/opt/orca-server/bin/orca-ide" auth login
"$HOME/.local/opt/orca-server/bin/orca-ide" pair --mobile --relay
```

Use the actual binary path if it differs. In the AWS console's browser connection, leave the foreground terminal open and use a second **Connect** terminal tab for sign-in and pairing. Then in **Orca on the iPad**, choose **Pair**, paste the mobile offer in the app, or open its supported deep link privately. Expect the server name and connected project list. A desktop runtime access link is a different type of offer. [Orca pairing without restarting](https://orca.dev/docs/remote-servers#pair-without-restarting-the-server)

### Tailscale or an existing trusted private network

Use direct pairing when this route already works, or if Relay is unavailable or unsuitable and the researcher approves a private network. Tailscale is an authorized private network between the iPad and server, even on different physical networks.

1. **On the iPad**, install the official Tailscale app if it is missing, open it, sign in to the agreed network and allow the iPad's VPN configuration prompt when appropriate. Expect Tailscale to show **Connected**. Reuse an organization's existing approved Tailscale network where applicable. [Tailscale on iPad and iPhone](https://tailscale.com/docs/install/ios)
2. **On the Linux server**, reuse Tailscale if working. If absent, follow the official package instructions for that distribution. For mainstream Linux, the vendor also documents `curl -fsSL https://tailscale.com/install.sh | sh` and then `sudo tailscale up`. The first installs system software and the second joins a network. Use only after approval for those changes. Open the authentication URL privately and sign into the same authorized network. Expect the iPad and server to appear online. Verify policy permits this iPad to reach this host using `tailscale status` and get the server's private address using `tailscale ip -4`. [Tailscale on Linux](https://tailscale.com/docs/install/linux)
3. **On a new server**, start Orca with the verified private address, rather than the public EC2 IP. Run the pairing command from a second terminal under the same account. On a server that is already running on that private interface, use the pairing command alone. Below, the shell gets the server address from Tailscale. For an approved LAN use the verified private LAN address instead.

```sh
orca_private_ip="$(tailscale ip -4)" &&
  test -n "$orca_private_ip" &&
  "$HOME/.local/opt/orca-server/bin/orca-ide" serve --bind "$orca_private_ip" --pairing-address "$orca_private_ip" --refuse-public --no-pairing
```

```sh
orca_private_ip="$(tailscale ip -4)" &&
  test -n "$orca_private_ip" &&
  "$HOME/.local/opt/orca-server/bin/orca-ide" pair --mobile --address "$orca_private_ip"
```

4. **On the iPad**, use the mobile offer in the **Pair** screen as above. Expect the correct Linux host and its project list. A running server bound only to loopback is unreachable by a direct Tailscale link until its authorized connection route changes. Prefer Relay if supported, or obtain approval for a scoped bind change rather than opening a public port. Orca's link-only `--pairing-address` does not change the listener. [Orca listener and pairing flags](https://orca.dev/docs/remote-servers#alternative-orca-serve)

## Recover or keep the connection available

If Tailscale shows both devices but Orca cannot pair, verify the Orca process and version, approved interface and policy, the address embedded in the offer, and whether the offer is mobile, current and meant for that device. Reissue the right offer against the running server when supported. If both clients report an incompatible protocol, read their versions and agree on the compatible update before changing a host. If an already paired iPad disconnects, first reconnect to the same host on the same private path. A lost pairing is distinct from a stopped EC2 server or a stopped Codex or Claude process. Review host-side device grants if an offer is shared or a device is lost. Mobile pairing authorizes control of the host context it reaches. Keep it on approved accounts and devices.

A foreground server is tied to that terminal. For a persistent Linux host, the authorized execution AI can propose Orca's per-user service once the foreground route and network binding are verified. Show the effect of registration, logout and boot, and use `orca-ide serve service install --dry-run` with the intended `--command`, `--bind` and any other supported flags before applying. For the example installation, `--command "$HOME/.local/opt/orca-server/bin/orca-ide"` points to the actual CLI. Preserve the existing network boundary. Stop the owned foreground instance before starting its replacement service. `serve service status` checks the service. On Linux, a user service can stop at logout unless the administrator enables lingering for that account. Lingering lets a user's service keep running without that user logged in; it needs separate authorization. AWS instance stops end compute even with a service configured. Reconnect and read back the intended workspace and existing tabs after a restart, then confirm which agent sessions and Goal actually resumed. [Orca service and recovery](https://orca.dev/docs/remote-servers#orca-serve-as-a-service)

## Reach the protected conversation

After the expected host appears, use an authorized project folder on that host and the [workspace and protected Chat steps](orca-bootstrap.md). On a supported mobile build use **New workspace → Add project…** only when the app shows the intended connected host. If mobile cannot open a correctly scoped role, use an available protected host or paired desktop conversation to prepare it. Keep a blocked launch visible and continue product discovery while a safe route is pending. Confirm protection before the first tool-capable turn. On mobile, choose **Switch to chat view** if a supported role opens in terminal view. Expect a real message box on the chosen host. Pass the Handoff once. The execution AI takes over host checks, installation that is already authorized, scope binding, remaining collaboration setup and readiness. [Orca Mobile app capabilities](https://orca.dev/docs/mobile)
