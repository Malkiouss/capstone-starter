"""Devis TP8 : tarifs lus dans les catalogues publics AWS (us-east-1), sans compte AWS.

Usage : python3 infra-aws/cout.py
"""
import json
import urllib.request

BASE = "https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/{}/current/us-east-1/index.json"
HOURS = 730


def price(service, usage_type, operation=""):
    """Premier palier à la demande du type d'usage demandé."""
    with urllib.request.urlopen(BASE.format(service), timeout=60) as response:
        catalog = json.load(response)
    for sku, product in catalog["products"].items():
        attributes = product["attributes"]
        if attributes.get("usagetype") != usage_type or operation not in attributes.get("operation", ""):
            continue
        for term in catalog["terms"]["OnDemand"][sku].values():
            for dimension in term["priceDimensions"].values():
                if dimension.get("beginRange", "0") == "0":
                    return float(dimension["pricePerUnit"]["USD"]), catalog["publicationDate"]
    raise LookupError(usage_type)


vcpu, date_ecs = price("AmazonECS", "USE1-Fargate-ARM-vCPU-Hours:perCPU")
memory, _ = price("AmazonECS", "USE1-Fargate-ARM-GB-Hours")
cluster, date_eks = price("AmazonEKS", "USE1-AmazonEKS-Hours:perCluster")
alb, date_elb = price("AWSELB", "LoadBalancerUsage", "Application")
lcu, _ = price("AWSELB", "LCUUsage", "Application")
storage, date_s3 = price("AmazonS3", "TimedStorage-ByteHrs")
reads, _ = price("AmazonS3", "Requests-Tier2")

shared = {"Load balancer (ALB)": alb * HOURS, "Trafic ALB, 1 LCU en continu (majorant)": lcu * HOURS,
          "S3 : 10 Go et 10 000 lectures": storage * 10 + reads * 10_000}
architectures = {
    "A. ECS Fargate": {"2 tâches 0,25 vCPU / 0,5 Go": 2 * HOURS * (0.25 * vcpu + 0.5 * memory), **shared},
    # EKS ajoute 256 Mo par pod pour ses agents ; Fargate arrondit alors à 1 Go.
    "B. EKS Fargate": {"Plan de contrôle EKS": cluster * HOURS,
                       "2 pods 0,25 vCPU / 1 Go": 2 * HOURS * (0.25 * vcpu + 1.0 * memory), **shared},
}
print("Catalogues :", "ECS", date_ecs[:10], "| EKS", date_eks[:10], "| ELB", date_elb[:10], "| S3", date_s3[:10])
for name, lines in architectures.items():
    print(f"\n{name}")
    for label, amount in lines.items():
        print(f"  {label:<42} {amount:8.2f} USD/mois")
    print(f"  {'TOTAL':<42} {sum(lines.values()):8.2f} USD/mois")
