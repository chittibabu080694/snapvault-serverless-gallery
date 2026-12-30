# SnapVault — Serverless Cloud Photo Gallery

A full-stack serverless photo gallery built on AWS using **Amazon S3**, **AWS Lambda**, **API Gateway**, **DynamoDB**, and **AWS SAM**.

## Live Demo
- **Gallery Frontend:** http://snapvault-gallery-cb-2026.s3-website.ap-south-1.amazonaws.com/

## Architecture

1. **Frontend:** Static HTML/JS gallery hosted on Amazon S3 Static Website Hosting (`snapvault-gallery-cb-2026`).
2. **Upload Flow:**
   - Browser calls `POST /upload-url` (API Gateway → `GetUploadUrlFunction`).
   - Lambda validates file type and size (max 5 MB) and returns a presigned S3 PUT URL.
   - Browser uploads the image directly to S3 (`snapvault-uploads-chitti-sam`).
3. **Metadata Pipeline:**
   - S3 `ObjectCreated` event triggers `RecordPhotoFunction`.
   - Lambda writes `photo_id`, `s3_key`, `bucket`, `size`, and `uploaded_at` to DynamoDB (`snapvault-photos-sam`).
4. **Gallery Read Flow:**
   - Browser calls `GET /photos` (API Gateway → `ListPhotosFunction`).
   - Lambda scans DynamoDB and returns presigned S3 GET URLs for each photo.

## Key Debugging Lessons Learned

- **API Payload Mismatch (`400 Bad Request`):** Frontend sent `fileName` (camelCase) while Lambda expected `filename` (lowercase) alongside a missing comma in `JSON.stringify`.
- **DynamoDB Schema Validation (`ValidationException`):** Fixed `RecordPhotoFunction` to include the required partition key `photo_id` and aligned `ListPhotosFunction` to read `photo_id` and `s3_key`.
- **Frontend Parsing & UI Polish:** Updated `index.html` to parse `data.photos || []` instead of expecting a raw array, mapped `p.url` and `p.size`, and formatted clean captions (`Photo N • size KB`).

## Project Structure

- `backend/` — AWS SAM template (`template.yaml`) and Python Lambda functions (`get_upload_url`, `record_photo`, `list_photos`).
- `frontend/index.html` — Responsive static gallery UI with upload form and lightbox view.

## Deployment (Backend)

```bash
cd backend
sam build && sam deploy
