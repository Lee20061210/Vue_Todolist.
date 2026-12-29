import time
import math
from datetime import datetime

# 儲存場內車輛資訊：
# {'車牌號碼': {'entry_time': 入場時間戳記, 'spot': '車位編號', 'zone': '區域'}}
parking_lot = {}

# 設定各區空車位（依距離入口由近到遠排列：01最近，04最遠）
zones = {
    "A區（入口直行左側）": ["A-01", "A-02", "A-03", "A-04"],
    "B區（入口直行右側）": ["B-01", "B-02", "B-03", "B-04"],
    "C區（前方到底轉角）": ["C-01", "C-02", "C-03", "C-04"]
}

HOURLY_RATE = 30  # 每小時 30 元（未滿 1 小時以 1 小時計算）


def get_total_available():
    return sum(len(spots) for spots in zones.values())


# 功能 1：偵測車牌入場以及智慧自動配位（最大剩餘車位優先）
def car_entry(plate):
    plate = plate.strip().upper()
    if not plate:
        print("❌ 錯誤：車牌號碼不可為空！")
        return

    # 阻擋重複入場
    if plate in parking_lot:
        info = parking_lot[plate]
        print(f"🚫 [阻擋重複入場] 車牌 {plate} 已在場內（車位：【{info['spot']}】），請勿重複入場！")
        return

    # 檢查是否已滿位
    if get_total_available() == 0:
        print("🚫 抱歉，目前停車場已無空車位！")
        return

    # 最大剩餘車位優先：挑出目前空位最多的區域（若空位數相同，依 A -> B -> C 順序挑選）
    assigned_zone = max(zones.keys(), key=lambda z: len(zones[z]))
    # 取出該區離入口最近的車位（陣列第一個）
    assigned_spot = zones[assigned_zone].pop(0)
    entry_time = time.time()

    parking_lot[plate] = {
        'entry_time': entry_time,
        'spot': assigned_spot,
        'zone': assigned_zone
    }

    readable_time = datetime.fromtimestamp(entry_time).strftime('%Y-%m-%d %H:%M:%S')
    print(f"✅ [快速入場與自動配位成功] 車牌：{plate}")
    print(f"   ├─ 分配車位：【{assigned_spot}】")
    print(f"   ├─ 導引路線：請前往 {assigned_zone}（已為您避開擁擠車道）")
    print(f"   └─ 入場時間：{readable_time}")


# 功能 2：車輛出場（阻擋不在場車牌、結算時間與金額、釋出車位並重新排序）
def car_exit(plate):
    plate = plate.strip().upper()
    if not plate:
        print("❌ 錯誤：車牌號碼不可為空！")
        return

    # 功能 4（防呆）：阻擋不在場車牌出場
    if plate not in parking_lot:
        print(f"🚫 [阻擋不在場出場] 查無車牌 {plate} 的入場紀錄，無法出場！")
        return

    record = parking_lot.pop(plate)
    entry_time = record['entry_time']
    exit_time = time.time()
    spot = record['spot']
    zone = record['zone']

    # 計算停留時間與費用（未滿 1 小時以 1 小時計）
    duration_seconds = int(exit_time - entry_time)
    billed_hours = max(1, math.ceil((exit_time - entry_time) / 3600))
    total_fee = billed_hours * HOURLY_RATE

    # 歸還車位並重新排序，確保離入口最近的車位優先開放給下一台車
    zones[zone].append(spot)
    zones[zone].sort()

    entry_str = datetime.fromtimestamp(entry_time).strftime('%Y-%m-%d %H:%M:%S')
    exit_str = datetime.fromtimestamp(exit_time).strftime('%Y-%m-%d %H:%M:%S')

    print(f"💰 [車輛出場結算成功] 車牌：{plate}")
    print(f"   ├─ 釋出車位：【{spot}】（已重新開放給後續車輛）")
    print(f"   ├─ 入場時間：{entry_str}")
    print(f"   ├─ 出場時間：{exit_str}")
    print(f"   ├─ 停留總秒數：{duration_seconds} 秒（計費時數：{billed_hours} 小時）")
    print(f"   └─ 應繳金額：{total_fee} 元")


# 功能 3（加分功能）：尋車定位
def find_car(plate):
    plate = plate.strip().upper()
    if not plate:
        print("❌ 錯誤：車牌號碼不可為空！")
        return

    if plate not in parking_lot:
        print(f"🔍 [尋車定位] 場內查無車牌 {plate} 的停車紀錄。")
        return

    record = parking_lot[plate]
    entry_str = datetime.fromtimestamp(record['entry_time']).strftime('%Y-%m-%d %H:%M:%S')

    print(f"📍 [尋車定位成功] 車牌：{plate}")
    print(f"   ├─ 停放車位：【{record['spot']}】")
    print(f"   ├─ 所屬區域路線：{record['zone']}")
    print(f"   └─ 入場時間：{entry_str}")


# 功能 4：查看各區即時空位與場內車輛
def show_status():
    print("\n📊 【各區即時空位狀況】")
    for zone_name, spots in zones.items():
        spot_list = ", ".join(spots) if spots else "無空位"
        print(f"   • {zone_name}：剩餘 {len(spots)} 格（可用：{spot_list}）")

    print("\n🚗 【目前場內車輛清單】")
    if not parking_lot:
        print("   （目前場內無車輛）")
    else:
        for plate, info in parking_lot.items():
            entry_str = datetime.fromtimestamp(info['entry_time']).strftime('%Y-%m-%d %H:%M:%S')
            print(f"   • 車牌：{plate} ｜ 車位：【{info['spot']}】 ｜ 區域：{info['zone']} ｜ 入場：{entry_str}")


def main():
    while True:
        print("\n==================================================")
        print("🅿️ 智慧防堵塞停車場管理系統")
        print("==================================================")
        print(f"剩餘空車位：{get_total_available()} 格")
        print("1. 車輛入場（智慧分流自動配位）")
        print("2. 車輛出場（結算時間與釋出車位）")
        print("3. 尋車定位（輸入車牌查車位）")
        print("4. 查看各區即時空位與場內車輛")
        print("0. 離開系統")

        choice = input("請選擇操作項目 (0-4)：").strip()

        if choice == "1":
            plate = input("請輸入【入場】車牌號碼：")
            car_entry(plate)
        elif choice == "2":
            plate = input("請輸入【出場】車牌號碼：")
            car_exit(plate)
        elif choice == "3":
            plate = input("請輸入【查詢】車牌號碼：")
            find_car(plate)
        elif choice == "4":
            show_status()
        elif choice == "0":
            print("👋 感謝使用智慧防堵塞停車場管理系統，系統已關閉。")
            break
        else:
            print("⚠️ 無效的選項，請輸入 0 到 4 之間的數字！")


if __name__ == "__main__":
    main()
