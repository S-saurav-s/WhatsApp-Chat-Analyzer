import re
import pandas as pd


def preprocess(data):

    # Supports WhatsApp formats like:
    #
    # 26/01/2020, 4:19 pm - Message
    # 21/08/23, 1:05 pm - Message
    # 26/01/20, 4:19 pm - Message
    # 26/01/2020, 16:19 - Message
    # 21/08/23, 16:19 - Message
    #
    # Also handles the special Unicode space sometimes used before am/pm.

    pattern = (
        r'(\d{1,2}/\d{1,2}/\d{2,4})'
        r',\s*'
        r'(\d{1,2}:\d{2})'
        r'(?:\s*[\u00a0\u202f ]?\s*([aApP][mM]))?'
        r'\s*-\s*'
    )

    matches = list(re.finditer(pattern, data))

    messages = []
    dates = []

    for i, match in enumerate(matches):

        date_part = match.group(1)
        time_part = match.group(2)
        am_pm = match.group(3)

        # Build date string
        if am_pm:
            date_string = f"{date_part}, {time_part} {am_pm}"
        else:
            date_string = f"{date_part}, {time_part}"

        dates.append(date_string)

        # Message starts after timestamp
        start = match.end()

        # Message ends before next timestamp
        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(data)

        message = data[start:end].strip()

        messages.append(message)

    # Create dataframe
    df = pd.DataFrame({
        'user_message': messages,
        'message_date': dates
    })

    # If no messages were found
    if df.empty:
        return df

    # Clean special Unicode spaces
    df['message_date'] = (
        df['message_date']
        .str.replace('\u00a0', ' ', regex=False)
        .str.replace('\u202f', ' ', regex=False)
        .str.strip()
    )

    # Convert dates
    #
    # Handles:
    # 26/01/2020
    # 21/08/23
    # 26/01/20
    # 4:19 pm
    # 16:19
    #
    # dayfirst=True because WhatsApp export is DD/MM/YYYY

    df['message_date'] = pd.to_datetime(
        df['message_date'],
        dayfirst=True,
        format='mixed'
    )

    df.rename(
        columns={'message_date': 'date'},
        inplace=True
    )

    # --------------------------------------------------
    # Separate user and message
    # --------------------------------------------------

    users = []
    message_list = []

    for message in df['user_message']:

        # Example:
        #
        # Tanay Kamath (TSEC, CS): Hello
        #
        # becomes:
        #
        # user = Tanay Kamath (TSEC, CS)
        # message = Hello

        entry = re.split(
            r'([\w\W]+?):\s',
            message,
            maxsplit=1
        )

        if len(entry) >= 3:

            users.append(entry[1])
            message_list.append(entry[2])

        else:

            # System/group notification
            users.append('group_notification')
            message_list.append(entry[0])

    df['user'] = users
    df['message'] = message_list

    # Remove temporary column
    df.drop(
        columns=['user_message'],
        inplace=True
    )

    # --------------------------------------------------
    # Date information
    # --------------------------------------------------

    df['only_date'] = df['date'].dt.date

    df['year'] = df['date'].dt.year

    df['month_num'] = df['date'].dt.month

    df['month'] = df['date'].dt.month_name()

    df['day'] = df['date'].dt.day

    df['day_name'] = df['date'].dt.day_name()

    df['hour'] = df['date'].dt.hour

    df['minute'] = df['date'].dt.minute

    # --------------------------------------------------
    # Period
    # --------------------------------------------------

    period = []

    for hour in df['hour']:

        if hour == 23:

            period.append(
                str(hour) + "-" + "00"
            )

        elif hour == 0:

            period.append(
                "00-" + str(hour + 1)
            )

        else:

            period.append(
                str(hour) + "-" + str(hour + 1)
            )

    df['period'] = period

    return df