"""
南京信息工程大学校园网自动登录脚本
GitHub: https://github.com/3355190239/i-NUIST
"""

import requests
import json
import hashlib
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


class NUISTLogin:
    """南京信息工程大学校园网自动登录类"""
    
    # 错误码映射表
    ERROR_MAP = {
        'Passwd_Err': '密码错误',
        'UserName_Err': '用户名错误',
        'User_locked': '账号被锁定',
        'status_Err': '账号欠费或状态异常',
        'BindAttr_Err': '账号绑定属性错误',
        'Limit Users Err': '超出最大并发限制',
        '账户信息不完整': '请刷新页面或重新连接网络再试',
        '用户登录认证信息不完整': '请刷新页面或重新连接网络再试',
        '获取会话信息失败': '请连接i-NUIST网络后重试',
        'Status_Err': '状态错误，请确认运营商宽带账号是否欠费'
    }
    
    # 运营商映射
    CHANNEL_MAP = {
        "0": "关闭网络",
        "1": "校园网",
        "2": "中国移动",
        "3": "中国电信",
        "4": "中国联通"
    }
    
    def __init__(self, username: str, password: str, channel: str, ifautologin: str = "0",
                 base_url: str = "http://10.255.255.16", debug: bool = False):
        """
        初始化登录类
        
        Args:
            username: 学号/账号
            password: 密码
            channel: 运营商 (1校园网 2移动 3电信 4联通)
            base_url: 认证服务器地址
            debug: 是否打印调试信息
        """
        self.username = username
        self.password = password
        self.channel = channel
        self.ifautologin  = ifautologin
        self.base_url = base_url
        self.debug = debug
        self.ip = None
        self.session = requests.Session()
        
        # 固定加密密钥
        self.DEFAULT_KEY = "axaQiQpsdFAacccs"
        
        # 预设请求头
        self.session.headers.update({
            "Accept": "application/json, text/plain, */*",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Content-Type": "application/json;charset=gbk",
            "Origin": self.base_url,
            "Referer": f"{self.base_url}/",
        })
    
    def _log(self, *args, **kwargs):
        """内部日志方法"""
        if self.debug:
            print(*args, **kwargs)
    
    def _encrypt(self, data: str, key: str) -> str:
        """AES-ECB加密，返回十六进制字符串"""
        cipher = AES.new(key.encode('utf-8'), AES.MODE_ECB)
        return cipher.encrypt(pad(data.encode('utf-8'), AES.block_size)).hex()
    
    def _get_salt(self) -> str:
        """根据用户名生成加密盐"""
        return hashlib.sha256(
            (f"{self.DEFAULT_KEY}{self.username}").encode()
        ).hexdigest()[:16]
    
    def get_ip(self) -> bool:
        """获取本机IP地址"""
        self._log("📡 正在获取IP地址...")
        try:
            resp = self.session.get(
                f"{self.base_url}/api/v1/ip",
                timeout=5
            )
            self.ip = resp.json().get("data")
            if self.ip:
                self._log(f"✅ 获取IP成功: {self.ip}")
            else:
                self._log("❌ 获取IP失败")
            return bool(self.ip)
        except Exception as e:
            self._log(f"❌ 获取IP异常: {e}")
            return False
    
    def check_online(self) -> tuple:
        """
        检查当前账号是否在线
        
        Returns:
            (is_online, data): 是否在线, 服务器返回的数据
        """
        if not self.ip:
            raise ValueError("请先调用 get_ip() 获取IP地址")
        
        self._log("📡 正在查询在线状态...")
        
        data = {
            "getuseronlinestate": self._encrypt("on_or_off", self.DEFAULT_KEY),
            "user_ipadress": self._encrypt(self.ip, self.DEFAULT_KEY)
        }
        
        resp = self.session.post(
            f"{self.base_url}/api/v1/pre_login",
            data=json.dumps(data, separators=(',', ':')).encode('gbk'),
            timeout=10
        )
        
        result = resp.json()
        is_online = result.get("data", {}).get("useronlinestate") == "on"
        
        if self.debug:
            print(f"📡 响应: {json.dumps(result, ensure_ascii=False)}")
            if is_online:
                data = result.get("data", {})
                print(f"✅ 账号已在线")
                print(f"   👤 用户名: {data.get('username')}")
                print(f"   💰 余额: {data.get('balance', '0')}元")
                print(f"   ⏱️ 在线时长: {data.get('duration', '0')}秒")
                print(f"   🌐 运营商: {data.get('outport')}")
            else:
                print("📴 账号未在线")
        
        return is_online, result.get("data", {})
    
    def login(self) -> dict:
        """
        执行登录
        
        Returns:
            dict: 包含登录结果的字典
                - success: bool 是否成功
                - message: str 提示信息
                - data: dict 服务器返回的数据
        """
        if not self.ip:
            raise ValueError("请先调用 get_ip() 获取IP地址")
        
        self._log("⏳ 正在执行登录...")
        
        salt = self._get_salt()
        
        data = {
            "username": self._encrypt(self.username, self.DEFAULT_KEY),
            "password": self._encrypt(self.password, salt),
            "ifautologin": self._encrypt("0", salt),
            "channel": self._encrypt(self.channel, salt),
            "pagesign": self._encrypt("secondauth", salt),
            "usripadd": self._encrypt(self.ip, salt)
        }
        
        resp = self.session.post(
            f"{self.base_url}/api/v1/login",
            data=json.dumps(data, separators=(',', ':')).encode('gbk'),
            timeout=10
        )
        
        result = resp.json()
        
        # if self.debug:
        #     print(f"📡 登录响应: {json.dumps(result, ensure_ascii=False)}")
        
        if result.get("code") == 200:
            data = result.get("data", {})
            self._log("✅ 登录成功！")
            self._log(f"   用户名: {data.get('username')}")
            self._log(f"   运营商: {data.get('outport')}")
            self._log(f"   IP: {data.get('usripadd')}")
            
            return {
                "success": True,
                "message": "登录成功",
                "data": data
            }
        else:
            error_text = result.get("data", {}).get("text", "未知错误")
            error_msg = self.ERROR_MAP.get(error_text, f"服务器返回: {error_text}")
            self._log(f"❌ 登录失败: {error_msg}")
            
            return {
                "success": False,
                "message": error_msg,
                "data": result.get("data", {})
            }
    
    def logout(self) -> dict:
        """
        注销/下线
        
        Returns:
            dict: 包含注销结果的字典
                - success: bool 是否成功
                - message: str 提示信息
                - data: dict 服务器返回的数据
        """
        if not self.ip:
            raise ValueError("请先调用 get_ip() 获取IP地址")
        
        self._log("⏳ 正在执行注销...")
        
        salt = self._get_salt()
        
        data = {
            "username": self._encrypt(self.username, self.DEFAULT_KEY),
            "password": self._encrypt(self.password, salt),
            "ifautologin": self._encrypt("1", salt),
            "channel": self._encrypt("0", salt),           # 0 = 关闭网络
            "pagesign": self._encrypt("thirddauth", salt), # thirddauth = 注销
            "usripadd": self._encrypt(self.ip, salt)
        }
        
        resp = self.session.post(
            f"{self.base_url}/api/v1/login",
            data=json.dumps(data, separators=(',', ':')).encode('gbk'),
            timeout=10
        )
        
        result = resp.json()
        
        if self.debug:
            print(f"📡 注销响应: {json.dumps(result, ensure_ascii=False)}")
        
        if result.get("code") == 200:
            self._log("✅ 注销成功")
            return {
                "success": True,
                "message": "注销成功",
                "data": result.get("data", {})
            }
        else:
            error_text = result.get("data", {}).get("text", "未知错误")
            error_msg = self.ERROR_MAP.get(error_text, f"注销失败: {error_text}")
            self._log(f"❌ {error_msg}")
            
            return {
                "success": False,
                "message": error_msg,
                "data": result.get("data", {})
            }
    
    def auto_login(self, force_login: bool = False) -> dict:
        """
        自动登录（获取IP -> 检查在线 -> 登录）
        
        Args:
            force_login: True=强制注销后重新登录, False=检测到在线则跳过
        
        Returns:
            dict: 包含登录结果的字典
                - success: bool 是否成功
                - message: str 提示信息
                - data: dict 服务器返回的数据
        """
        self._log("===== I-NUIST校园网自动登录 =====")
        
        # 1. 获取IP
        if not self.get_ip():
            return {
                "success": False,
                "message": "获取IP失败，请检查是否连接到i-NUIST网络",
                "data": {}
            }
        
        # 2. 检查在线状态
        is_online, online_data = self.check_online()
        
        # 3. 如果强制登录且在线，先注销
        if is_online and force_login:
            self._log("⚠️ 强制登录模式，先注销当前在线...")
            logout_result = self.logout()
            if not logout_result["success"]:
                return {
                    "success": False,
                    "message": f"注销失败: {logout_result['message']}",
                    "data": logout_result.get("data", {})
                }
            # 注销成功后，稍等一秒再重新登录
            import time
            time.sleep(1)
            is_online = False
        
        # 4. 如果在线且不强制，直接返回
        if is_online:
            self._log("✅ 已在线，无需重复登录")
            return {
                "success": True,
                "message": "已在线，无需重复登录",
                "data": online_data
            }
        
        # 5. 执行登录
        return self.login()
    
    def force_login(self) -> dict:
        """
        强制登录（忽略在线状态，直接登录，不会自动注销）
        
        Returns:
            dict: 包含登录结果的字典
        """
        self._log("===== I-NUIST校园网强制登录 =====")
        
        # 1. 获取IP
        if not self.get_ip():
            return {
                "success": False,
                "message": "获取IP失败，请检查是否连接到i-NUIST网络",
                "data": {}
            }
        
        # 2. 直接登录
        return self.login()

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
    FORCE_LOGIN = False    # True=强制注销后重新登录，False=检测到在线则跳过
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