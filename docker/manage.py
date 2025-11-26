#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
News Crawler Container Management Tool - supercronic
"""

import os
import sys
import subprocess
import time
from pathlib import Path


def run_command(cmd, shell=True, capture_output=True):
    """Execute a system command."""
    try:
        result = subprocess.run(
            cmd, shell=shell, capture_output=capture_output, text=True
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)


def manual_run():
    """Manually run the crawler once."""
    print("🔄 Manually running the crawler...")
    try:
        result = subprocess.run(
            ["python", "main.py"], cwd="/app", capture_output=False, text=True
        )
        if result.returncode == 0:
            print("✅ Execution complete")
        else:
            print(f"❌ Execution failed with exit code: {result.returncode}")
    except Exception as e:
        print(f"❌ Execution error: {e}")


def parse_cron_schedule(cron_expr):
    """Parse a cron expression and return a human-readable description."""
    if not cron_expr or cron_expr == "Not set":
        return "Not set"
    
    try:
        parts = cron_expr.strip().split()
        if len(parts) != 5:
            return f"Original expression: {cron_expr}"
        
        minute, hour, day, month, weekday = parts
        
        # Analyze minute
        if minute == "*":
            minute_desc = "every minute"
        elif minute.startswith("*/"):
            interval = minute[2:]
            minute_desc = f"every {interval} minutes"
        elif "," in minute:
            minute_desc = f"at minute {minute}"
        else:
            minute_desc = f"at minute {minute}"
        
        # Analyze hour
        if hour == "*":
            hour_desc = "every hour"
        elif hour.startswith("*/"):
            interval = hour[2:]
            hour_desc = f"every {interval} hours"
        elif "," in hour:
            hour_desc = f"at hour(s) {hour}"
        else:
            hour_desc = f"at hour {hour}"
        
        # Analyze day
        if day == "*":
            day_desc = "every day"
        elif day.startswith("*/"):
            interval = day[2:]
            day_desc = f"every {interval} days"
        else:
            day_desc = f"on day {day} of the month"
        
        # Analyze month
        if month == "*":
            month_desc = "every month"
        else:
            month_desc = f"in month {month}"
        
        # Analyze weekday
        weekday_names = {
            "0": "Sunday", "1": "Monday", "2": "Tuesday", "3": "Wednesday",
            "4": "Thursday", "5": "Friday", "6": "Saturday", "7": "Sunday"
        }
        if weekday == "*":
            weekday_desc = ""
        else:
            weekday_desc = f"on {weekday_names.get(weekday, weekday)}"
        
        # Combine descriptions
        if minute.startswith("*/") and hour == "*" and day == "*" and month == "*" and weekday == "*":
            # Simple interval pattern, e.g., */30 * * * *
            return f"Runs every {minute[2:]} minutes"
        elif hour != "*" and minute != "*" and day == "*" and month == "*" and weekday == "*":
            # Specific time every day, e.g., 0 9 * * *
            return f"Runs daily at {hour}:{minute.zfill(2)}"
        elif weekday != "*" and day == "*":
            # Specific time on a weekday
            return f"Runs {weekday_desc} at {hour}:{minute.zfill(2)}"
        else:
            # Complex pattern, show detailed info
            desc_parts = [part for part in [month_desc, day_desc, weekday_desc, hour_desc, minute_desc] if part and part not in ["every month", "every day", "every hour"]]
            if desc_parts:
                return "Runs " + " ".join(desc_parts)
            else:
                return f"Complex expression: {cron_expr}"
    
    except Exception as e:
        return f"Failed to parse: {cron_expr}"


def show_status():
    """Display the container status."""
    print("📊 Container Status:")

    # Check PID 1 status
    supercronic_is_pid1 = False
    pid1_cmdline = ""
    try:
        with open('/proc/1/cmdline', 'r') as f:
            pid1_cmdline = f.read().replace('\x00', ' ').strip()
        print(f"  🔍 PID 1 Process: {pid1_cmdline}")
        
        if "supercronic" in pid1_cmdline.lower():
            print("  ✅ supercronic is correctly running as PID 1")
            supercronic_is_pid1 = True
        else:
            print("  ❌ PID 1 is not supercronic")
            print(f"  📋 Actual PID 1: {pid1_cmdline}")
    except Exception as e:
        print(f"  ❌ Unable to read PID 1 information: {e}")

    # Check environment variables
    cron_schedule = os.environ.get("CRON_SCHEDULE", "Not set")
    run_mode = os.environ.get("RUN_MODE", "Not set")
    immediate_run = os.environ.get("IMMEDIATE_RUN", "Not set")
    
    print(f"  ⚙️ Run Configuration:")
    print(f"    CRON_SCHEDULE: {cron_schedule}")
    
    # Parse and display the meaning of the cron expression
    cron_description = parse_cron_schedule(cron_schedule)
    print(f"    ⏰ Execution Frequency: {cron_description}")
    
    print(f"    RUN_MODE: {run_mode}")
    print(f"    IMMEDIATE_RUN: {immediate_run}")

    # Check configuration files
    config_files = ["/app/config/config.yaml", "/app/config/frequency_words.txt"]
    print("  📁 Configuration Files:")
    for file_path in config_files:
        if Path(file_path).exists():
            print(f"    ✅ {Path(file_path).name}")
        else:
            print(f"    ❌ {Path(file_path).name} is missing")

    # Check key files
    key_files = [
        ("/usr/local/bin/supercronic-linux-amd64", "supercronic binary"),
        ("/usr/local/bin/supercronic", "supercronic symlink"),
        ("/tmp/crontab", "crontab file"),
        ("/entrypoint.sh", "entrypoint script")
    ]
    
    print("  📂 Key File Check:")
    for file_path, description in key_files:
        if Path(file_path).exists():
            print(f"    ✅ {description}: Exists")
            # For crontab file, display content
            if file_path == "/tmp/crontab":
                try:
                    with open(file_path, 'r') as f:
                        crontab_content = f.read().strip()
                        print(f"         Content: {crontab_content}")
                except:
                    pass
        else:
            print(f"    ❌ {description}: Does not exist")

    # Check container uptime
    print("  ⏱️ Container Time Information:")
    try:
        # Check the start time of PID 1
        with open('/proc/1/stat', 'r') as f:
            stat_content = f.read().strip().split()
            if len(stat_content) >= 22:
                # starttime is the 22nd field (index 21)
                starttime_ticks = int(stat_content[21])
                
                # Read system boot time
                with open('/proc/stat', 'r') as stat_f:
                    for line in stat_f:
                        if line.startswith('btime'):
                            boot_time = int(line.split()[1])
                            break
                    else:
                        boot_time = 0
                
                # Read system clock ticks per second
                clock_ticks = os.sysconf(os.sysconf_names['SC_CLK_TCK'])
                
                if boot_time > 0:
                    pid1_start_time = boot_time + (starttime_ticks / clock_ticks)
                    current_time = time.time()
                    uptime_seconds = int(current_time - pid1_start_time)
                    uptime_minutes = uptime_seconds // 60
                    uptime_hours = uptime_minutes // 60
                    
                    if uptime_hours > 0:
                        print(f"    PID 1 Uptime: {uptime_hours} hours {uptime_minutes % 60} minutes")
                    else:
                        print(f"    PID 1 Uptime: {uptime_minutes} minutes ({uptime_seconds} seconds)")
                else:
                    print(f"    PID 1 Uptime: Cannot be accurately calculated")
            else:
                print("    ❌ Failed to parse PID 1 statistics")
    except Exception as e:
        print(f"    ❌ Time check failed: {e}")

    # Status summary and recommendations
    print("  📊 Status Summary:")
    if supercronic_is_pid1:
        print("    ✅ supercronic is correctly running as PID 1")
        print("    ✅ Scheduled tasks should work normally")
        
        # Display current schedule information
        if cron_schedule != "Not set":
            print(f"    ⏰ Current Schedule: {cron_description}")
            
            # Provide some common schedule recommendations
            if "minutes" in cron_description and "every 30 minutes" not in cron_description and "every 60 minutes" not in cron_description:
                print("    💡 Frequent execution mode, suitable for real-time monitoring")
            elif "hour" in cron_description:
                print("    💡 Hourly execution mode, suitable for regular summaries")
            elif "day" in cron_description:
                print("    💡 Daily execution mode, suitable for daily reports")
        
        print("    💡 If scheduled tasks are not running, check:")
        print("       • If the crontab format is correct")
        print("       • If the timezone setting is correct")
        print("       • If there are errors in the application")
    else:
        print("    ❌ supercronic status is abnormal")
        if pid1_cmdline:
            print(f"    📋 Current PID 1: {pid1_cmdline}")
        print("    💡 Recommended actions:")
        print("       • Restart the container: docker restart trend-radar")
        print("       • Check container logs: docker logs trend-radar")

    # Display log check recommendations
    print("  📋 Health Check:")
    print("    • View full container logs: docker logs trend-radar")
    print("    • View real-time logs: docker logs -f trend-radar")
    print("    • Run a manual test: python manage.py run")
    print("    • Restart the container service: docker restart trend-radar")


def show_config():
    """Display the current configuration."""
    print("⚙️ Current Configuration:")

    env_vars = [
        "CRON_SCHEDULE",
        "RUN_MODE",
        "IMMEDIATE_RUN",
        "FEISHU_WEBHOOK_URL",
        "DINGTALK_WEBHOOK_URL",
        "WEWORK_WEBHOOK_URL",
        "TELEGRAM_BOT_TOKEN",
        "TELEGRAM_CHAT_ID",
        "CONFIG_PATH",
        "FREQUENCY_WORDS_PATH",
    ]

    for var in env_vars:
        value = os.environ.get(var, "Not set")
        # Hide sensitive information
        if any(sensitive in var for sensitive in ["WEBHOOK", "TOKEN", "KEY"]):
            if value and value != "Not set":
                masked_value = value[:10] + "***" if len(value) > 10 else "***"
                print(f"  {var}: {masked_value}")
            else:
                print(f"  {var}: {value}")
        else:
            print(f"  {var}: {value}")

    crontab_file = "/tmp/crontab"
    if Path(crontab_file).exists():
        print("  📅 Crontab Content:")
        try:
            with open(crontab_file, "r") as f:
                content = f.read().strip()
                print(f"    {content}")
        except Exception as e:
            print(f"    Failed to read: {e}")
    else:
        print("  📅 Crontab file does not exist")


def show_files():
    """Display the output files."""
    print("📁 Output Files:")

    output_dir = Path("/app/output")
    if not output_dir.exists():
        print("  📭 Output directory does not exist")
        return

    # Display recent files
    date_dirs = sorted([d for d in output_dir.iterdir() if d.is_dir()], reverse=True)

    if not date_dirs:
        print("  📭 Output directory is empty")
        return

    # Display files from the last 2 days
    for date_dir in date_dirs[:2]:
        print(f"  📅 {date_dir.name}:")
        for subdir in ["html", "txt"]:
            sub_path = date_dir / subdir
            if sub_path.exists():
                files = list(sub_path.glob("*"))
                if files:
                    recent_files = sorted(
                        files, key=lambda x: x.stat().st_mtime, reverse=True
                    )[:3]
                    print(f"    📂 {subdir}: {len(files)} files")
                    for file in recent_files:
                        mtime = time.ctime(file.stat().st_mtime)
                        size_kb = file.stat().st_size // 1024
                        print(
                            f"      📄 {file.name} ({size_kb}KB, {mtime.split()[3][:5]})"
                        )
                else:
                    print(f"    📂 {subdir}: Empty")


def show_logs():
    """Display real-time logs."""
    print("📋 Real-time Logs (Press Ctrl+C to exit):")
    print("💡 Tip: This will display the output of the PID 1 process")
    try:
        # Try multiple methods to view logs
        log_files = [
            "/proc/1/fd/1",  # Standard output of PID 1
            "/proc/1/fd/2",  # Standard error of PID 1
        ]
        
        for log_file in log_files:
            if Path(log_file).exists():
                print(f"📄 Trying to read: {log_file}")
                subprocess.run(["tail", "-f", log_file], check=True)
                break
        else:
            print("📋 Cannot find standard log files, suggest using: docker logs trend-radar")
            
    except KeyboardInterrupt:
        print("\n👋 Exiting log view")
    except Exception as e:
        print(f"❌ Failed to view logs: {e}")
        print("💡 Suggest using: docker logs trend-radar")


def restart_supercronic():
    """Restart the supercronic process."""
    print("🔄 Restarting supercronic...")
    print("⚠️ Note: supercronic is PID 1 and cannot be restarted directly")
    
    # Check the current PID 1
    try:
        with open('/proc/1/cmdline', 'r') as f:
            pid1_cmdline = f.read().replace('\x00', ' ').strip()
        print(f"  🔍 Current PID 1: {pid1_cmdline}")
        
        if "supercronic" in pid1_cmdline.lower():
            print("  ✅ PID 1 is supercronic")
            print("  💡 To restart supercronic, you need to restart the entire container:")
            print("    docker restart trend-radar")
        else:
            print("  ❌ PID 1 is not supercronic, this is an abnormal state")
            print("  💡 It is recommended to restart the container to fix the issue:")
            print("    docker restart trend-radar")
    except Exception as e:
        print(f"  ❌ Failed to check PID 1: {e}")
        print("  💡 It is recommended to restart the container: docker restart trend-radar")


def show_help():
    """Display help information."""
    help_text = """
🐳 TrendRadar Container Management Tool

📋 Command List:
  run         - Manually run the crawler once
  status      - Display the container's running status
  config      - Display the current configuration
  files       - Display the output files
  logs        - View real-time logs
  restart     - Restart instructions
  help        - Display this help message

📖 Usage Examples:
  # Execute inside the container
  python manage.py run
  python manage.py status
  python manage.py logs
  
  # Execute on the host machine
  docker exec -it trend-radar python manage.py run
  docker exec -it trend-radar python manage.py status
  docker logs trend-radar

💡 Common Operations Guide:
  1. Check running status: status
     - Check if supercronic is PID 1
     - Check configuration and key files
     - View cron schedule settings
  
  2. Run a manual test: run
     - Immediately run a news crawl
     - Test if the application is working correctly
  
  3. View logs: logs
     - Monitor the running status in real-time
     - You can also use: docker logs trend-radar
  
  4. Restart the service: restart
     - Since supercronic is PID 1, you need to restart the entire container
     - Use: docker restart trend-radar
"""
    print(help_text)


def main():
    if len(sys.argv) < 2:
        show_help()
        return

    command = sys.argv[1]
    commands = {
        "run": manual_run,
        "status": show_status,
        "config": show_config,
        "files": show_files,
        "logs": show_logs,
        "restart": restart_supercronic,
        "help": show_help,
    }

    if command in commands:
        try:
            commands[command]()
        except KeyboardInterrupt:
            print("\n👋 Operation cancelled")
        except Exception as e:
            print(f"❌ Execution error: {e}")
    else:
        print(f"❌ Unknown command: {command}")
        print("Run 'python manage.py help' to see available commands")


if __name__ == "__main__":
    main()
