# Cursor Network Drops Diagnosis - December 13, 2025

## Problem

Cursor IDE experiencing frequent network drops/connection errors.

## Root Cause Analysis

### Primary Issue: Wireless Packet Drops on 5GHz

**Interface:** `wlp6s0` (Wireless)
- **Band:** 5GHz (Channel 157, 5.785 GHz) ✅
- **Total RX packets:** 2,438,257
- **Dropped packets:** 27,990 (1.15% packet loss)
- **Status:** Interface is UP and connected
- **Signal:** -47 dBm (Good, but Link Quality: 63/70)
- **Power Management:** ON ⚠️ (May cause packet drops)
- **Impact:** Packet loss causes intermittent connection failures

**Note:** Despite being on 5GHz (which should have less interference), packet drops are occurring. This suggests:
1. Power management may be causing drops
2. Channel congestion (multiple 5GHz networks on same channel)
3. Router/AP issues
4. Driver/firmware issues

### Secondary Issues

1. **Multiple Cursor Backend Connections**
   - Cursor maintains 7+ simultaneous connections to AWS servers
   - One connection shows 80 bytes in send queue (possible slow/stuck connection)
   - Connections to: 54.145.39.240, 54.157.160.145, 75.2.76.8, 50.19.221.111, etc.

2. **Connection Timeouts**
   - HTTPS connection to `api2.cursor.sh` can timeout
   - DNS resolution works (multiple IPs resolved)
   - Connection establishes but may hang during TLS handshake

## Network Statistics

```
Interface: wlp6s0 (Wireless)
  RX: 2,649,464,224 bytes / 2,438,257 packets
  RX dropped: 27,990 packets (1.15% loss)
  TX: 1,297,342,021 bytes / 1,208,749 packets
  TX errors: 0
```

## Active Cursor Connections

```
tcp ESTAB 192.168.2.22:53272 → 54.145.39.240:443
tcp ESTAB 192.168.2.22:46174 → 54.157.160.145:443
tcp ESTAB 192.168.2.22:35614 → 75.2.76.8:443
tcp ESTAB 192.168.2.22:55778 → 50.19.221.111:443 (80 bytes queued)
tcp ESTAB 192.168.2.22:48904 → 104.18.19.125:443
tcp ESTAB 192.168.2.22:41596 → 35.174.66.108:443
tcp ESTAB 192.168.2.22:39134 → 18.209.151.231:443
```

## Potential Causes

1. **Wireless Signal Quality**
   - Weak signal strength
   - Interference from other devices
   - Router/access point issues

2. **Network Congestion**
   - High network usage
   - Bandwidth limitations
   - Router overload

3. **Driver/Firmware Issues**
   - Outdated wireless driver
   - Firmware bugs
   - Power management issues

4. **Cursor Backend Issues**
   - Backend server instability
   - Rate limiting
   - Connection pool exhaustion

## Recommended Fixes

### Immediate Actions

1. **Check Wireless Signal Strength**
   ```bash
   iwconfig wlp6s0 | grep -i quality
   # or
   iw dev wlp6s0 link
   ```

2. **Check Router/AP Status**
   - Verify router is functioning properly
   - Check for firmware updates
   - Restart router if needed

3. **Restart NetworkManager**
   ```bash
   sudo systemctl restart NetworkManager
   ```

4. **Check for Interference**
   - Move closer to router
   - Change WiFi channel (if possible)
   - Check for other devices causing interference

### Short-term Fixes

1. **Disable Wireless Power Management** ⚠️ **CRITICAL - Power Management is ON**
   ```bash
   # Disable power saving (likely causing packet drops)
   sudo iwconfig wlp6s0 power off
   
   # Verify it's off
   iwconfig wlp6s0 | grep -i power
   ```
   **Why:** Power management can cause the WiFi adapter to sleep, dropping packets. This is a common cause of packet drops on 5GHz.

2. **Update Wireless Driver**
   ```bash
   # Check current driver
   lspci | grep -i network
   # Update if needed
   sudo apt update && sudo apt upgrade
   ```

3. **Check Network Buffer Sizes**
   ```bash
   # Check current buffer sizes
   sysctl net.core.rmem_max
   sysctl net.core.wmem_max
   ```

4. **Try Ethernet Connection**
   - If available, use wired connection
   - Eliminates wireless packet drops
   - More stable for Cursor backend connections

### Long-term Solutions

1. **Optimize Wireless Settings**
   - ✅ Already on 5GHz band (Channel 157)
   - **Disable power management permanently** (see below)
   - Check for channel congestion (multiple networks on same channel)
   - Adjust MTU size if needed
   - Configure QoS on router

2. **Permanently Disable Power Management**
   ```bash
   # Create NetworkManager config to disable power saving
   sudo nano /etc/NetworkManager/conf.d/wifi-powersave.conf
   # Add:
   [connection]
   wifi.powersave = 2  # 2 = disable power saving
   
   # Restart NetworkManager
   sudo systemctl restart NetworkManager
   ```

2. **Monitor Network Health**
   ```bash
   # Continuous monitoring
   watch -n 1 'ip -s link show wlp6s0 | grep -A 2 "RX\|TX"'
   ```

3. **Cursor Settings**
   - Disable auto-updates temporarily
   - Reduce telemetry/analytics
   - Check Cursor network settings

4. **System-level Fixes**
   - Update system packages
   - Update wireless firmware
   - Check system logs for errors

## Diagnostic Commands

### Check Current Status
```bash
# Network interface stats
ip -s link show wlp6s0

# Active connections
ss -tunp | grep cursor

# Signal strength
iw dev wlp6s0 link

# Test Cursor backend
curl -v --max-time 10 https://api2.cursor.sh
```

### Monitor Packet Drops
```bash
# Watch for increasing drops
watch -n 5 'ip -s link show wlp6s0 | grep dropped'
```

### Check System Logs
```bash
# Network-related errors
dmesg | grep -i "network\|wifi\|wlan"
journalctl -u NetworkManager --since "1 hour ago"
```

## Expected Outcomes

After applying fixes:
- ✅ Reduced packet drops (< 0.1%)
- ✅ Stable Cursor connections
- ✅ No connection timeout popups
- ✅ Faster Cursor response times

## Status

**Current:** ⚠️ **Active Issue** - 1.15% packet loss causing connection drops  
**Priority:** **HIGH** - Affects Cursor stability  
**Impact:** Connection errors, timeouts, possible FileWatcher crashes

---

**Next Steps:**
1. Check wireless signal strength
2. Restart NetworkManager
3. Consider using Ethernet if available
4. Monitor packet drops after fixes
