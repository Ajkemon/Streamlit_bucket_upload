import os
import time
from collections import Counter
from datetime import datetime

import boto3
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError

# Estimated price per request in USD for S3 Standard in eu-west-1.
PRICES = {
    "list_buckets": 0.005 / 1000,
    "put_object": 0.005 / 1000,
    "list_objects_v2": 0.005 / 1000,
    "delete_object": 0,
}

# What the app did behind the scenes while drawing the page
under_the_hood = []


def add_under_the_hood(timestamp, service, event, comment):
    under_the_hood.append({"Time": timestamp, "Service": service, "Event": event, "Comment": comment})


def log_s3_call(event, response, start):
    latency_ms = (time.perf_counter() - start) * 1000
    est_cost = PRICES[event]
    add_under_the_hood(
        datetime.now(), "s3", event,
        f"request ID {response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
    )


def display_under_the_hood():
    with st.expander("Under the hood"):
        st.dataframe(under_the_hood, hide_index=True)


st.set_page_config(page_title="My S3 buckets", page_icon="🪣")
st.title("🪣 My S3 buckets")

# Stop with an error if an environment variable is missing
required = ["APP_USERNAME", "APP_PASSWORD", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_DEFAULT_REGION"]
missing = [name for name in required if not os.environ.get(name)]
if missing:
    st.error(f"Missing environment variables: {', '.join(missing)}")
    st.stop()

# Log in with the username and password from the environment variables
username = st.text_input("Username")
password = st.text_input("Password", type="password")
if username != os.environ["APP_USERNAME"] or password != os.environ["APP_PASSWORD"]:
    st.stop()

# boto3 reads AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and AWS_DEFAULT_REGION from the environment
try:
    s3 = boto3.client("s3")
    start = time.perf_counter()
    response = s3.list_buckets()
    log_s3_call("list_buckets", response, start)
except (ClientError, BotoCoreError) as e:
    st.error(f"Could not list the buckets: {e}")
    st.stop()

buckets = response["Buckets"]
st.metric("Buckets", len(buckets))
if buckets:
    selected_bucket = st.selectbox("Choose a bucket", [bucket["Name"] for bucket in buckets])

    uploaded_file = st.file_uploader("Choose a file to upload")
    if st.button("Upload") and uploaded_file is not None:
        try:
            start = time.perf_counter()
            upload_response = s3.put_object(
                Bucket=selected_bucket,
                Key=uploaded_file.name,
                Body=uploaded_file.getvalue(),
            )
            log_s3_call("put_object", upload_response, start)
            st.success(f"Uploaded {uploaded_file.name}.")
        except (ClientError, BotoCoreError) as e:
            st.error(f"Could not upload the file: {e}")

    st.subheader("Files in bucket")
    try:
        start = time.perf_counter()
        objects_response = s3.list_objects_v2(Bucket=selected_bucket)
        log_s3_call("list_objects_v2", objects_response, start)
        objects = objects_response.get("Contents", [])
    except (ClientError, BotoCoreError) as e:
        st.error(f"Could not list files in the bucket: {e}")
        objects = None

    if objects is not None:
        if not objects:
            st.info("This bucket is empty.")
        else:
            selected_file = st.selectbox("Choose a file to delete", [item["Key"] for item in objects])
            if st.button("Delete"):
                try:
                    start = time.perf_counter()
                    delete_response = s3.delete_object(Bucket=selected_bucket, Key=selected_file)
                    log_s3_call("delete_object", delete_response, start)
                    st.success(f"Deleted {selected_file}.")
                    objects = [item for item in objects if item["Key"] != selected_file]
                except (ClientError, BotoCoreError) as e:
                    st.error(f"Could not delete the file: {e}")

            if objects:
                st.dataframe(
                    [
                        {
                            "Name": item["Key"],
                            "Size (bytes)": item["Size"],
                            "Last modified": item["LastModified"],
                        }
                        for item in objects
                    ],
                    hide_index=True,
                )
            else:
                st.info("This bucket is empty.")
else:
    st.info("No buckets found.")

if buckets:
    st.subheader("Buckets created per day")
    st.bar_chart(Counter(bucket["CreationDate"].date() for bucket in buckets))

display_under_the_hood()
