from login import NUISTLogin

# ===================== 使用示例 =====================

if __name__ == "__main__":
    import sys
    
    # ===================== 配置区（只改这里）=====================
    USERNAME = "your_username"      # 请替换为你的学号/账号
    PASSWORD = "your_password"      # 请替换为你的密码
    CHANNEL = "1"          # 默认网络供应商配置 # "1": 校园网, "2": 中国移动, "3": 中国电信, "4": 中国联通
    IFAUTOLOGIN = "0"      # 是否自动登录 ('1' 或 '0')
    BASE_URL = "http://10.255.255.16"
    DEBUG = True           # True=打印调试信息，False=静默运行
    FORCE_LOGIN = True     # True=强制注销后重新登录，False=检测到在线则跳过
    # ===========================================================
    
    # 解析命令行参数 (支持 username=xxx password=xxx 格式)
    for arg in sys.argv[1:]:
        if '=' in arg:
            key, value = arg.split('=', 1)
            if key == 'username':
                USERNAME = value
            elif key == 'password':
                PASSWORD = value
            elif key == 'channel':
                CHANNEL = value
            elif key == 'ifautologin':
                IFAUTOLOGIN = value
            elif key == 'debug':
                DEBUG = value.lower() in ('true', '1', 'yes')
            elif key == 'force':
                FORCE_LOGIN = value.lower() in ('true', '1', 'yes')
    
    # 创建登录实例
    nuist = NUISTLogin(
        username=USERNAME,
        password=PASSWORD,
        channel=CHANNEL,
        ifautologin=IFAUTOLOGIN,
        base_url=BASE_URL,
        debug=DEBUG
    )
    
    # 执行自动登录（根据 FORCE_LOGIN 决定是否强制）
    result = nuist.auto_login(force_login=FORCE_LOGIN)
    
    # 打印最终结果
    print(f"\n📌 结果: {result['message']}")
    if result['success'] and result.get('data'):
        data = result['data']
        if 'username' in data:
            print(f"   👤 用户名: {data.get('username')}")
        if 'outport' in data:
            print(f"   🌐 运营商: {data.get('outport')}")
        if 'usripadd' in data:
            print(f"   📍 IP: {data.get('usripadd')}")
        if 'balance' in data:
            print(f"   💰 余额: {data.get('balance', '0')}元")
        if 'duration' in data:
            print(f"   ⏱️ 在线时长: {data.get('duration', '0')}秒")
    
    # 如果需要单独执行注销
    # result = nuist.logout()
    # print(result['message'])