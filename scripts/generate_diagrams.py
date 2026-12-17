"""Writes docs/diagrams/architecture.drawio (9 pages). Run: python scripts/generate_diagrams.py
Export: draw.io -x -f png -p <page, from 1> -o docs/diagrams/<n>.png docs/diagrams/architecture.drawio
"""

import pathlib
from xml.sax.saxutils import escape

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "diagrams" / "architecture.drawio"

# One color meaning on every page
OURS = "#1971C2"  # built in this repo
EXT = "#E8590C"  # outside systems and people's tools
DATA = "#2B8A3E"  # data stores, queues, caches
INFRA = "#495057"  # hosting, CI, network
RED = "#C92A2A"  # failure path
GREY = "#868E96"
FILL = {OURS: "#E7F5FF", EXT: "#FFF4E6", DATA: "#EBFBEE", INFRA: "#F1F3F5", RED: "#FFF5F5"}

# AWS architecture icon colors (official categories)
AWS_COMPUTE = "#ED7100"
AWS_DB = "#C925D1"
AWS_STORAGE = "#7AA116"
AWS_NET = "#8C4FFF"
AWS_SEC = "#DD344C"
AWS_MGMT = "#E7157B"
AWS_APP = "#E7157B"


class Page:
    def __init__(self, key, name, w=1500, h=900):
        self.key, self.name, self.w, self.h = key, name, w, h
        self.cells, self.n = [], 1

    def id(self):
        self.n += 1
        return f"{self.key}{self.n}"

    def add(self, style, value="", x=0, y=0, w=120, h=60, parent="1", edge=False, src=None, tgt=None, points=None):
        cid = self.id()
        a = f'id="{cid}" value="{escape(value, {chr(34): "&quot;"})}" style="{style}" parent="{parent}"'
        if edge:
            a += ' edge="1"' + (f' source="{src}"' if src else "") + (f' target="{tgt}"' if tgt else "")
            pts = ""
            if points:
                pts = '<Array as="points">' + "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points) + "</Array>"
            geo = f'<mxGeometry relative="1" as="geometry">{pts}</mxGeometry>'
        else:
            a += ' vertex="1"'
            geo = f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>'
        self.cells.append(f"<mxCell {a}>{geo}</mxCell>")
        return cid

    def title(self, text, sub=""):
        self.add("text;html=1;fontSize=20;fontStyle=1;align=left;verticalAlign=middle;", text, 40, 16, 1000, 32)
        if sub:
            self.add(
                "text;html=1;fontSize=12;fontColor=#495057;align=left;verticalAlign=middle;", sub, 40, 46, 1300, 22
            )

    def box(self, label, x, y, w, h, color, bold=False, size=12):
        return self.add(
            f"rounded=1;arcSize=8;html=1;whiteSpace=wrap;fillColor={FILL.get(color, '#FFFFFF')};strokeColor={color};"
            f"strokeWidth=1.5;fontSize={size};{'fontStyle=1;' if bold else ''}",
            label,
            x,
            y,
            w,
            h,
        )

    def db(self, label, x, y, w=120, h=74, color=DATA):
        return self.add(
            f"shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=10;html=1;whiteSpace=wrap;fillColor={FILL[color]};"
            f"strokeColor={color};strokeWidth=1.5;fontSize=11;",
            label,
            x,
            y,
            w,
            h,
        )

    def queue(self, label, x, y, w=150, h=48):
        return self.add(
            f"shape=mxgraph.basic.layered_rect;dx=8;html=1;whiteSpace=wrap;fillColor={FILL[DATA]};strokeColor={DATA};"
            "strokeWidth=1.5;fontSize=11;",
            label,
            x,
            y,
            w,
            h,
        )

    def redis(self, label, x, y, size=54):
        # Official Redis logo shape from the draw.io "mscae" / "cisco" set is not stable; use the AWS ElastiCache icon.
        return self.aws("elasticache_for_redis", label, x, y, AWS_DB, size)

    def group(self, label, x, y, w, h, color, dashed=True):
        return self.add(
            f"rounded=1;arcSize=3;html=1;fillColor=none;{'dashed=1;' if dashed else ''}strokeColor={color};strokeWidth=2;"
            f"verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontStyle=1;fontColor={color};fontSize=12;",
            label,
            x,
            y,
            w,
            h,
        )

    def aws_group(self, kind, label, x, y, w, h, stroke, dashed=False):
        icons = {
            "cloud": "group_aws_cloud_alt",
            "region": "group_region",
            "vpc": "group_vpc2",
            "public": "group_security_group",
            "private": "group_security_group",
            "az": None,
        }
        icon = icons.get(kind)
        style = (
            f"points=[];outlineConnect=0;html=1;whiteSpace=wrap;fontSize=12;fontStyle=1;container=1;collapsible=0;"
            f"recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.{icon};strokeColor={stroke};fillColor=none;"
            f"verticalAlign=top;align=left;spacingLeft=30;fontColor={stroke};{'dashed=1;' if dashed else 'dashed=0;'}"
            if icon
            else f"rounded=0;html=1;fillColor=none;dashed=1;strokeColor={stroke};verticalAlign=top;align=center;fontColor={stroke};fontSize=12;fontStyle=1;"
        )
        return self.add(style, label, x, y, w, h)

    def aws(self, res, label, x, y, color, size=54):
        return self.add(
            f"sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;fillColor={color};strokeColor=#ffffff;dashed=0;"
            f"verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=11;fontStyle=0;aspect=fixed;"
            f"shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{res};labelBackgroundColor=#FFFFFF;",
            label,
            x,
            y,
            size,
            size,
        )

    def person(self, label, x, y):
        return self.add(
            "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fontSize=12;"
            "strokeColor=#343A40;fillColor=#FFFFFF;",
            label,
            x,
            y,
            30,
            56,
        )

    def arrow(self, s, t, label="", color=GREY, dashed=False, points=None, both=False):
        return self.add(
            f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor={color};strokeWidth=1.5;"
            f"fontSize=10;labelBackgroundColor=#FFFFFF;{'dashed=1;' if dashed else ''}{'startArrow=block;startFill=1;' if both else ''}",
            label,
            edge=True,
            src=s,
            tgt=t,
            points=points,
        )

    def line(self, s, t, label=""):
        return self.add(
            f"endArrow=none;html=1;strokeColor={GREY};fontSize=10;labelBackgroundColor=#FFFFFF;",
            label,
            edge=True,
            src=s,
            tgt=t,
        )

    def text(self, label, x, y, w=300, h=24, size=11, bold=False, color="#212529", align="left"):
        return self.add(
            f"text;html=1;whiteSpace=wrap;align={align};verticalAlign=middle;fontSize={size};fontColor={color};"
            f"{'fontStyle=1;' if bold else ''}",
            label,
            x,
            y,
            w,
            h,
        )

    def legend(self, x, y):
        self.text("Legend", x, y, 120, 20, 12, True)
        for i, (c, t) in enumerate(
            [
                (OURS, "Built in this repo"),
                (EXT, "Outside system / user tool"),
                (DATA, "Data store / queue / cache"),
                (INFRA, "Hosting / CI / network"),
                (RED, "Failure path"),
            ]
        ):
            self.add(
                f"rounded=1;html=1;fillColor={FILL[c]};strokeColor={c};strokeWidth=1.5;", "", x, y + 26 + i * 22, 16, 14
            )
            self.text(t, x + 24, y + 21 + i * 22, 190, 22, 11)

    def table(self, title, fields, x, y, color=DATA, w=240):
        h = 26 + 16 * len(fields)
        cid = self.add(
            f"swimlane;fontStyle=1;startSize=26;fillColor={FILL.get(color, '#fff')};strokeColor={color};html=1;fontSize=12;",
            title,
            x,
            y,
            w,
            h,
        )
        self.add(
            "text;html=1;align=left;verticalAlign=top;spacingLeft=6;fontSize=10;whiteSpace=wrap;",
            "<br>".join(fields),
            0,
            26,
            w,
            h - 26,
            parent=cid,
        )
        return cid

    def az(self, path, label, x, y, size=50):
        return self.add(
            f"image;aspect=fixed;html=1;points=[];align=center;fontSize=11;image=img/lib/azure2/{path}.svg;"
            "verticalLabelPosition=bottom;verticalAlign=top;labelBackgroundColor=#FFFFFF;",
            label,
            x,
            y,
            size,
            size,
        )

    def phone(self, label, x, y, color=OURS):
        return self.add(
            f"shape=mxgraph.android.phone2;strokeWidth=2;html=1;fillColor={FILL[color]};strokeColor={color};"
            "verticalLabelPosition=bottom;verticalAlign=top;fontSize=11;whiteSpace=wrap;",
            label,
            x,
            y,
            50,
            90,
        )

    def state(self, label, x, y, color=OURS, w=150, h=50):
        return self.add(
            f"rounded=1;arcSize=30;html=1;whiteSpace=wrap;fillColor={FILL[color]};strokeColor={color};fontSize=11;",
            label,
            x,
            y,
            w,
            h,
        )

    def dot(self, x, y):
        return self.add("ellipse;html=1;fillColor=#212529;strokeColor=none;", "", x, y, 20, 20)

    def xml(self):
        edges = [c for c in self.cells if 'edge="1"' in c]
        others = [c for c in self.cells if 'edge="1"' not in c]
        body = '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(edges + others)
        return (
            f'<diagram id="{self.key}" name="{escape(self.name)}"><mxGraphModel dx="{self.w}" dy="{self.h}" grid="1" gridSize="10" '
            f'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.w}" '
            f'pageHeight="{self.h}" math="0" shadow="0"><root>{body}</root></mxGraphModel></diagram>'
        )


pages = []


def msg(p, xs, a, b, label, y, color="#212529"):
    p.add(
        f"endArrow=block;endFill=1;html=1;strokeColor={color};fontSize=10;labelBackgroundColor=#FFFFFF;verticalAlign=bottom;fontColor={color};",
        label,
        edge=True,
    )
    p.cells[-1] = p.cells[-1].replace(
        '<mxGeometry relative="1" as="geometry"></mxGeometry>',
        f'<mxGeometry relative="1" as="geometry"><mxPoint x="{xs[a]}" y="{y}" as="sourcePoint"/><mxPoint x="{xs[b]}" y="{y}" as="targetPoint"/></mxGeometry>'
        if a != b
        # A call to itself: a short loop to the right of the lifeline.
        else f'<mxGeometry relative="1" as="geometry"><mxPoint x="{xs[a]}" y="{y - 8}" as="sourcePoint"/><mxPoint x="{xs[a]}" y="{y + 8}" as="targetPoint"/>'
        f'<Array as="points"><mxPoint x="{xs[a] + 40}" y="{y - 8}"/><mxPoint x="{xs[a] + 40}" y="{y + 8}"/></Array></mxGeometry>',
    )


def lifelines(p, cols, top=90, gap=270, x0=60, height=780):
    xs = []
    for i, (n, c) in enumerate(cols):
        x = x0 + i * gap
        xs.append(x + 90)
        p.box(f"<b>{n}</b>", x, top, 180, 40, c)
        p.add(
            f"line;strokeWidth=1;direction=south;html=1;dashed=1;strokeColor={GREY};", "", x + 89, top + 40, 2, height
        )
    return xs


# 1 System context
p = Page("ctx", "1 System context", 1500, 680)
p.title("System context", "Push code, get a running, monitored service on Kubernetes. No tickets.")
dev = p.person("Developer", 80, 150)
plat = p.person("Platform team", 80, 400)
sys_ = p.box("<b>Internal developer platform</b><br>portal, golden paths,<br>GitOps delivery, observability", 560, 260, 300, 110, OURS, size=13)
gh = p.box("GitHub<br>(repos, Actions, OIDC)", 1120, 150, 220, 70, EXT)
aws = p.box("AWS<br>(EKS, ECR, Secrets)", 1120, 290, 220, 70, EXT)
users = p.box("Service users", 1120, 430, 220, 60, EXT)
p.arrow(dev, sys_, "scaffold, push, view")
p.arrow(plat, sys_, "run addons, set policy")
p.arrow(sys_, gh, "repos + pipelines")
p.arrow(sys_, aws, "deploy + run")
p.arrow(aws, users, "serve", points=[(1230, 400)])
pages.append(p)

# 2 Containers
p = Page("cont", "2 Containers", 1850, 860)
p.title("Containers", "Backstage scaffolds, GitHub Actions builds, ArgoCD deploys, Karpenter sizes the cluster")
portal = p.box("<b>Backstage</b><br>portal + catalog +<br>golden-path templates", 60, 150, 220, 100, OURS)
git = p.box("GitHub<br>(service repos)", 60, 340, 220, 70, EXT)
gha = p.box("GitHub Actions<br>(OIDC, build, push)", 60, 520, 220, 80, OURS)
ecr = p.db("ECR<br>(images)", 360, 530, 160, 80)
argo = p.box("<b>ArgoCD</b><br>app-of-apps,<br>auto-sync + self-heal", 620, 320, 230, 100, OURS)
eks = p.box("<b>EKS</b> (dev cluster)", 980, 150, 820, 70, INFRA)
karp = p.box("<b>Karpenter</b><br>nodes on demand", 980, 260, 200, 80, OURS)
svcs = p.box("Services<br>(web, api, worker)", 1220, 260, 200, 80, OURS)
eso = p.box("External Secrets<br>(AWS Secrets Manager)", 1460, 260, 220, 80, OURS)
obs = p.box("<b>Observability</b><br>Prometheus, Grafana,<br>Loki, Tempo, OTel", 980, 420, 260, 110, DATA)
cost = p.box("Kubecost<br>(cost per team)", 1300, 440, 200, 70, OURS)
sm = p.db("AWS Secrets Manager", 1500, 540, 190, 70)
p.arrow(portal, git, "scaffold repo")
p.arrow(git, gha, "on push")
p.arrow(gha, ecr, "push image")
p.arrow(git, argo, "manifests", points=[(590, 375)])
p.arrow(argo, karp, "apply workloads")
p.arrow(karp, svcs, "schedules")
p.arrow(ecr, svcs, "pull image", dashed=True, points=[(440, 300)])
p.arrow(eso, sm, "fetch secrets", color=DATA)
p.arrow(svcs, obs, "metrics / logs / traces", points=[(1320, 360)])
pages.append(p)

# 3 Deployment (AWS)
p = Page("dep", "3 Deployment (AWS)", 1600, 820)
p.title("Deployment", "One EKS cluster: a small platform node group, Karpenter nodes for everything else")
p.aws_group("vpc", "VPC 10.70.0.0/16 (3 AZ)", 40, 100, 1120, 640, AWS_NET)
p.aws_group("private", "Private subnets (nodes + pods)", 80, 150, 1040, 450, AWS_SEC)
p.aws("elastic_kubernetes_service", "EKS", 140, 220, AWS_COMPUTE)
p.group("Platform node group (m6i.large x2)", 300, 190, 360, 130, INFRA)
p.box("ArgoCD, Karpenter,<br>observability", 330, 230, 300, 60, OURS)
p.group("Karpenter nodes (on demand)", 300, 350, 360, 180, INFRA)
p.box("web", 330, 400, 90, 50, OURS)
p.box("api", 440, 400, 90, 50, OURS)
p.box("worker", 550, 400, 90, 50, OURS)
p.box("scaled to the workloads,<br>consolidated when idle", 330, 465, 300, 45, GREY)
p.aws("elastic_container_registry", "ECR", 760, 220, AWS_COMPUTE)
p.aws("secrets_manager", "Secrets<br>Manager", 760, 360, AWS_SEC)
p.aws("identity_and_access_management", "IAM OIDC<br>(GitHub + IRSA)", 760, 490, AWS_SEC)
p.box("GitHub Actions<br>(assumes role via OIDC)", 1240, 240, 220, 70, EXT)
p.box("Control Tower / Terragrunt<br>manage the account + state", 1240, 420, 240, 80, INFRA)
pages.append(p)

# 4 Golden path (data/control flow)
p = Page("flow", "4 Golden path", 1750, 520)
p.title("Golden path", "From a form in the portal to a running, monitored service")
steps = [
    ("Developer picks<br>template in Backstage", OURS),
    ("Scaffolder makes<br>a repo", OURS),
    ("GitHub Actions:<br>build, push ECR<br>(OIDC)", OURS),
    ("Commit manifests<br>+ ArgoCD App", DATA),
    ("ArgoCD syncs<br>to EKS", OURS),
    ("Karpenter adds<br>a node", OURS),
    ("Running +<br>scraped by<br>Prometheus", DATA),
]
prev = None
for i, (t, c) in enumerate(steps):
    b = p.box(t, 60 + i * 235, 180, 190, 110, c)
    if prev:
        p.arrow(prev, b, "")
    prev = b
p.box("No tickets, no manual kubectl: the commit is the deploy, self-heal keeps it that way", 60, 360, 1630, 46, GREY)
pages.append(p)

# 5 Sequence (with failure path)
p = Page("seq", "5 Sequence: ship a change", 1550, 920)
cols = [("Developer", OURS), ("GitHub Actions", EXT), ("ECR", DATA), ("ArgoCD", OURS), ("EKS", INFRA)]
xs = lifelines(p, cols, top=90, gap=300, height=720)
msg(p, xs, 0, 1, "git push", 150)
msg(p, xs, 1, 1, "assume role (OIDC, no keys)", 210, color=OURS)
msg(p, xs, 1, 2, "build + push image", 280)
msg(p, xs, 1, 3, "commit image tag", 340, color=OURS)
msg(p, xs, 3, 4, "sync manifests", 400, color=OURS)
msg(p, xs, 4, 3, "Healthy", 460)
msg(p, xs, 3, 0, "Synced + Healthy", 520)
p.box("Failure path: image pull or probe fails", xs[3] - 100, 580, 460, 40, RED)
msg(p, xs, 4, 3, "Degraded", 640, color=RED)
msg(p, xs, 3, 3, "self-heal: retry sync", 700, color=RED)
msg(p, xs, 3, 0, "alert fires (Prometheus)", 760, color=RED)
pages.append(p)

# 6 Use cases
p = Page("uc", "6 Use cases", 1400, 640)
p.group("Internal developer platform", 420, 110, 560, 470, OURS)
dev = p.person("Developer", 80, 180)
plat = p.person("Platform team", 80, 430)
cases = [
    ("Scaffold a service", 150),
    ("Ship via GitOps", 220),
    ("View logs, metrics, traces", 290),
    ("Roll back a release", 360),
    ("Manage addons + policy", 430),
    ("See cost per team", 500),
]
cids = [p.state(t, 560, y, OURS, w=300, h=46) for t, y in cases]
for cid in cids[:4]:
    p.arrow(dev, cid, "")
for cid in cids[4:]:
    p.arrow(plat, cid, "")
pages.append(p)

# 7 Repo / module view
p = Page("mod", "7 Repository layout", 1500, 660)
p.title("Repository layout", "Infra, delivery and templates in one platform repo; services get their own repos")
p.table("terraform/modules", ["network (VPC)", "cluster (EKS + Karpenter)", "platform (OIDC, IRSA, ECR)"], 60, 120, OURS, w=250)
p.table("live (Terragrunt)", ["dev/network", "dev/cluster", "dev/platform", "remote state + provider"], 340, 120, OURS, w=240)
p.table("platform/argocd", ["root (app-of-apps)", "projects (platform, services)", "apps/* (addons + services)"], 620, 120, OURS, w=250)
p.table("platform/addons", ["kube-prometheus-stack", "loki, tempo", "external-secrets, kubecost"], 920, 120, OURS, w=250)
p.table("templates/golden-path", ["template.yaml", "skeleton (code, Dockerfile,", "k8s, CI, catalog-info)"], 340, 360, OURS, w=250)
p.table("services/*", ["svc-web, svc-api, svc-worker", "src + Dockerfile", "k8s (kustomize)"], 620, 360, OURS, w=250)
p.table("backstage", ["app-config.yaml", "catalog-info.yaml"], 920, 360, OURS, w=250)
pages.append(p)

# 8 Catalog / control model
p = Page("erd", "8 Catalog and delivery model", 1500, 660)
p.title("Catalog and delivery model", "Backstage entities (left) map to ArgoCD delivery objects (right)")
e_sys = p.table("System", ["name PK", "internal-developer-platform"], 60, 130, DATA, w=240)
e_comp = p.table("Component", ["name PK", "system FK", "type (web/api/service)", "owner FK"], 60, 300, DATA, w=240)
e_grp = p.table("Group", ["name PK", "platform-team"], 60, 490, DATA, w=240)
e_tmpl = p.table("Template", ["name PK", "golden-path-service", "parameters, steps"], 420, 130, DATA, w=240)
e_proj = p.table("AppProject", ["name PK", "platform | services", "allowed repos + dests"], 900, 130, OURS, w=250)
e_app = p.table("Application", ["name PK", "project FK", "source repo + path", "sync policy"], 900, 320, OURS, w=250)
p.arrow(e_comp, e_sys, "", dashed=True)
p.arrow(e_grp, e_comp, "owns", dashed=True)
p.arrow(e_tmpl, e_comp, "scaffolds", dashed=True, points=[(540, 280)])
p.arrow(e_app, e_proj, "", dashed=True)
p.arrow(e_comp, e_app, "argocd/app-name", dashed=True, points=[(690, 360)])
pages.append(p)

# 9 State machines
p = Page("st", "9 State machines", 1500, 560)
p.title("State machines", "ArgoCD Application sync (top) and a Karpenter node's life (bottom)")
d = p.dot(40, 165)
s1 = p.state("OutOfSync", 90, 150)
s2 = p.state("Syncing", 330, 150, OURS)
s3 = p.state("Synced + Healthy", 580, 150, DATA)
s4 = p.state("Degraded", 850, 150, RED)
p.arrow(d, s1, "commit")
p.arrow(s1, s2, "auto-sync")
p.arrow(s2, s3, "resources healthy")
p.arrow(s3, s1, "drift / new commit", dashed=True, points=[(660, 250), (175, 250)])
p.arrow(s2, s4, "probe / pull fails", color=RED)
p.arrow(s4, s2, "self-heal retry", dashed=True, color=RED)
h0 = p.dot(40, 410)
h1 = p.state("pending pod", 90, 395)
h2 = p.state("node provisioned", 350, 395, OURS)
h3 = p.state("pod running", 640, 395, DATA)
h4 = p.state("consolidated", 900, 395)
p.arrow(h0, h1, "unschedulable")
p.arrow(h1, h2, "Karpenter launches")
p.arrow(h2, h3, "scheduled")
p.arrow(h3, h4, "idle / cheaper fit", dashed=True)
pages.append(p)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text('<mxfile host="generate_diagrams.py">' + "".join(pg.xml() for pg in pages) + "</mxfile>\n", encoding="utf-8")
print(f"{OUT}: {len(pages)} pages")
