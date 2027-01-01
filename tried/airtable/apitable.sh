# The steps in APITable 1.10.0-beta.3, because newer images don't start: see ../airtable.toml. This is the image that its makers pack "for demo or testing purpose": https://github.com/apitable/apitable#installation
RESTLESS=1 # the server never stops working

server() {
  box apitable apitable -v apitable_data:/apitable
  answers 900 http://localhost/
}
