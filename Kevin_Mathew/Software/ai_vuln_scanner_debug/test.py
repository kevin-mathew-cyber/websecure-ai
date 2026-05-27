from zapv2 import ZAPv2
import time

# If you're running your Python script on the host machine:
ZAP_ADDRESS = 'localhost'
ZAP_PORT    = '8080'
API_KEY     = ''  # you disabled the key in your docker-compose

# Initialize the client
zap = ZAPv2(
    apikey=API_KEY,
    proxies={
        'http':  f'http://{ZAP_ADDRESS}:{ZAP_PORT}',
        'https': f'http://{ZAP_ADDRESS}:{ZAP_PORT}',
    }
)

# 1) Access version to verify connection
print("ZAP version:", zap.core.version)

# 2) Tell ZAP to open a URL (so that it populates the Sites tree)
target     = 'https://blank.page'

zap.urlopen(target)

# Start spider with maxChildren
spider_scan_id = zap.spider.scan(target)
print("Spider scan ID:", spider_scan_id)

# Start active scan (no maxChildren for active scan)
ascan_id = zap.ascan.scan(target)
print("Active scan ID:", ascan_id)

# 3) Poll the spider status until done
while int(zap.spider.status(spider_scan_id)) < 100:
    print("Spider progress %:", zap.spider.status(spider_scan_id))
    time.sleep(2)

# 4) Poll the active scan status until done
while int(zap.ascan.status(ascan_id)) < 100:
    print("Active scan progress %:", zap.ascan.status(ascan_id))
    time.sleep(5)

# 5) Get alerts
alerts = zap.core.alerts()
print(alerts)
for alert in alerts:
    print(f"{alert['alert']} at {alert['uri']}")
