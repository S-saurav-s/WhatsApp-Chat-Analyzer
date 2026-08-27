# Fetch Total Num of Messages
# import pandas as pd
# from collections import Counter
# import emoji
# def fetch_msg(selected_user,df):
#
#     if selected_user == 'Overall':
#         print(df.shape[0])
#         return df.shape[0]
#
#     else:
#         return df[df['user'] == selected_user].shape[0]
#
#
#
# # Fetch Total Num of Words
#
# def fetch_words(selected_user, df):
#     if selected_user == 'Overall':
#         words = []
#         for msg in df['message']:
#             words.extend(msg.split())
#
#         return len(words)
#
#     else:
#         new_df = df[df['user'] == selected_user]
#         words = []
#         for msg in new_df['message']:
#             words.extend(msg.split())
#
#         return len(words)
#
#
# # Fetch num of media msg
#
# def fetch_media_msg(selected_user,df):
#     if selected_user == 'Overall':
#         return df[df['message'] == '<Media omitted>\n'].shape[0]
#
#     else:
#         new_df = df[df['user'] == selected_user]
#         return new_df[new_df['message'] == '<Media omitted>\n'].shape[0]
#
# # Fetch Links
#
# from urlextract import URLExtract
# extractor = URLExtract()
#
# def fetch_links(selected_user, df):
#         if selected_user == 'Overall':
#             links = []
#             for msg in df['message']:
#                 links.extend(extractor.find_urls(msg))
#             return len(links)
#
#         else:
#             new_df = df[df['user'] == selected_user]
#             links = []
#             for msg in new_df['message']:
#                 links.extend(extractor.find_urls(msg))
#             return len(links)
#
#
# import matplotlib.pyplot as plt
# def most_busy_users(df):
#     x = df['user'].value_counts().head(2)
#     df = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
#         columns={'user': 'name', 'count': 'percent'})
#     df.drop(2, inplace=True)  # Deletes the row with index 2
#     return x, df
#
#
# # Create wordcloud
#
# from wordcloud import WordCloud
#
# def create_wordcloud(selected_user, df):
#     if selected_user != 'Overall':
#        df = df[df['user'] == selected_user]
#
#     wc = WordCloud(width=500, height=500, min_font_size=10, background_color='white')
#     df_wc = wc.generate(df['message'].str.cat(sep=" "))
#     return df_wc
#
#
#
# def most_common_words(selected_user,df):
#
#     f = open('stop_hinglish.txt','r')
#     stop_words = f.read()
#
#     if selected_user != 'Overall':
#         df = df[df['user'] == selected_user]
#
#     temp = df[df['user'] != 'group_notification']
#     temp = temp[temp['message'] != '<Media omitted>\n']
#
#     words = []
#
#     for message in temp['message']:
#         for word in message.lower().split():
#             if word not in stop_words:
#                 words.append(word)
#
#     most_common_df = pd.DataFrame(Counter(words).most_common(20))
#     return most_common_df
#
# def emoji_helper(selected_user, df):
#     if selected_user != 'Overall':
#         df = df[df['user'] == selected_user]
#
#     emojis = []
#     for message in df['message']:
#         emojis.extend([c for c in message if c in emoji.EMOJI_DATA])
#
#     emoji_df = pd.DataFrame(Counter(emojis).most_common(len(Counter(emojis))))
#
#     return emoji_df
#
#
#
# def monthly_timeline(selected_user,df):
#
#     if selected_user != 'Overall':
#         df = df[df['user'] == selected_user]
#
#     timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()
#
#     time = []
#     for i in range(timeline.shape[0]):
#         time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))
#
#     timeline['time'] = time
#
#     return timeline
#
# def daily_timeline(selected_user,df):
#
#     if selected_user != 'Overall':
#         df = df[df['user'] == selected_user]
#
#     daily_timeline = df.groupby('only_date').count()['message'].reset_index()
#
#     return daily_timeline
#
# def week_activity_map(selected_user,df):
#
#     if selected_user != 'Overall':
#         df = df[df['user'] == selected_user]
#
#     return df['day_name'].value_counts()
#
# def month_activity_map(selected_user,df):
#
#     if selected_user != 'Overall':
#         df = df[df['user'] == selected_user]
#
#     return df['month'].value_counts()
#
# def activity_heatmap(selected_user,df):
#
#     if selected_user != 'Overall':
#         df = df[df['user'] == selected_user]
#
#     user_heatmap = df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)
#
#     return user_heatmap


















from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import emoji
import streamlit as st

extract = URLExtract()

def fetch_stats(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    # fetch the number of messages
    num_messages = df.shape[0]

    # fetch the total number of words
    words = []
    for message in df['message']:
        words.extend(message.split())

    # fetch number of media messages
    num_media_messages = df[df['message'] == '<Media omitted>\n'].shape[0]

    # fetch number of links shared
    links = []
    for message in df['message']:
        links.extend(extract.find_urls(message))

    return num_messages,len(words),num_media_messages,len(links)

# def most_busy_users(df):
#     x = df['user'].value_counts().head()
#     df = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
#         columns={'percent': 'name', 'count': 'user'})
#     print(df)
#     return x,df

def most_busy_users(df):

    df = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
        columns={'user': 'name', 'count': 'percent'})
    # df.drop(2, inplace=True)  # Deletes the row with index 2
    df.drop(df[df['name'] == 'group_notification'].index, inplace=True)
    x = df['name'].value_counts().head()

    return x, df

def create_wordcloud(selected_user,df):

    f = open('stop_hinglish.txt', 'r')
    stop_words = f.read()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'].str.strip() != '<Media omitted>']

    def remove_stop_words(message):
        y = []
        for word in message.lower().split():
            if word not in stop_words:
                y.append(word)
        return " ".join(y)

    wc = WordCloud(width=500,height=500,min_font_size=10,background_color='white')
    temp['message'] = temp['message'].apply(remove_stop_words)
    df_wc = wc.generate(temp['message'].str.cat(sep=" "))
    return df_wc



def most_common_words(selected_user,df):

    f = open('stop_hinglish.txt','r')
    stop_words = f.read()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
#not need to include because we don't want to count them so ignore it.
    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'].str.strip() != '<Media omitted>']

    words = []

    for message in temp['message']:
        for word in message.lower().split():
            if word not in stop_words:
                words.append(word)

    most_common_df = pd.DataFrame(Counter(words).most_common(20))
    return most_common_df

def emoji_helper(selected_user,df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    emojis = []
    for message in df['message']:
        emojis.extend([c for c in message if c in emoji.EMOJI_DATA])

    emoji_df = pd.DataFrame(Counter(emojis).most_common(len(Counter(emojis))))

    return emoji_df

def monthly_timeline(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()

    time = []
    for i in range(timeline.shape[0]):
        time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))

    timeline['time'] = time

    return timeline

def daily_timeline(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    daily_timeline = df.groupby('only_date').count()['message'].reset_index()

    return daily_timeline

def week_activity_map(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['day_name'].value_counts()

def month_activity_map(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['month'].value_counts()

def activity_heatmap(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)

    return user_heatmap













