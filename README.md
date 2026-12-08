# Streamlit S3 file manager

A small [Streamlit](https://streamlit.io/) app for managing files in Amazon S3.
After signing in, choose one of your buckets, upload a file, view the bucket's
objects, or select an object to delete. The app also shows the number of
buckets, a chart of their creation dates, and an **Under the hood** panel with
details about successful S3 API requests.

## Requirements

- Python 3.13 or later
- An AWS account with access to the S3 buckets you want to manage
- AWS credentials and the app's login values, provided through environment
  variables

The project dependencies are declared in `pyproject.toml` and pinned in
`uv.lock`. Streamlit Community Cloud uses the lockfile to install them.

## Configure

Set the following environment variables before starting the app:

| Variable | Purpose |
| --- | --- |
| `APP_USERNAME` | Username required to sign in to the app |
| `APP_PASSWORD` | Password required to sign in to the app |
| `AWS_ACCESS_KEY_ID` | AWS access key used by boto3 |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key used by boto3 |
| `AWS_DEFAULT_REGION` | AWS region for the S3 client (for example, `eu-west-1`) |

For example, in a macOS or Linux terminal, export your own values (do not
commit credentials to source control):

```sh
export APP_USERNAME="your-username"
export APP_PASSWORD="your-password"
export AWS_ACCESS_KEY_ID="your-access-key-id"
export AWS_SECRET_ACCESS_KEY="your-secret-access-key"
export AWS_DEFAULT_REGION="eu-west-1"
```

The app reads environment variables directly; it does not load a `.env` file
itself.

The AWS identity needs permission to list buckets and objects, upload objects,
and delete objects. Scope bucket-level permissions to the intended buckets.

## Install and run

```sh
python -m pip install streamlit boto3
streamlit run streamlit_app.py
```

Open the local URL printed by Streamlit, then sign in with `APP_USERNAME` and
`APP_PASSWORD`.

## Use

1. Select a bucket from the dropdown.
2. Choose a file and click **Upload**. The object's key is the file's name.
3. Review the objects' names, sizes, and last-modified times in the table.
4. Choose an object and click **Delete** to remove it from the bucket.

An empty bucket is reported in the app. AWS client errors are displayed in the
page rather than as a traceback.

## Request cost estimates

The **Under the hood** panel shows the S3 operation, AWS request ID, elapsed
time, and estimated request cost for successful calls. Estimates use the
published S3 Standard rates for `eu-west-1`: PUT and LIST requests are
$0.005 per 1,000 requests; DELETE requests are free. These estimates cover
requests only, not storage, data transfer, or other AWS charges. See the
[Amazon S3 pricing page](https://aws.amazon.com/s3/pricing/).
