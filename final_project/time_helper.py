import time

# time_helper.py
def strftime(fmt, time_tuple):
    replacements = {
        "%Y": "{:04d}".format(time_tuple[0]),  # Year
        "%m": "{:02d}".format(time_tuple[1]),  # Month
        "%d": "{:02d}".format(time_tuple[2]),  # Day
        "%H": "{:02d}".format(time_tuple[3]),  # Hour
        "%M": "{:02d}".format(time_tuple[4]),  # Minute
        "%S": "{:02d}".format(time_tuple[5]),  # Second
    }

    for key, value in replacements.items():
        fmt = fmt.replace(key, value)

    return fmt

# Example usage
if __name__ == "__main__":
    import time
    current_time = time.localtime()
    print(strftime("%Y-%m-%d %H:%M:%S", current_time))
