Introduction
The Domo Product APIs are the APIs that drive the entire Domo platform behind the scenes. Anything you can do via the user interface in Domo can be done via the Product APIs. The official documentation for these APIs can be found here: Domo Developer - Product APIs Overview. Now that I am a Domo employee, I will be working with them to pull my efforts into the official documentation over time. But, we wanted to provide the community with this information ASAP, which is why this Postman collection is being shared outside of the official documentation.
Disclaimer
This Postman collection is unofficial and not provided by Domo, Inc. I have been given permission by Domo to share this Postman collection with the Domo Community. However, use of this Postman collection is at your own risk. The Product APIs are subject to change without notice. You are responsible for anything done using these APIs. It is recommended to use them in a sandbox environment first so you don't accidentally mess up something in production. And it is not recommended to ever use these APIs with system critical processes.
While this Postman collection is extensive, it isn't 100% comprehensive. Some endpoints and possible field values are missing. Most endpoints don't have response examples yet. I plan to continue to update this collection over time. If you fork this collection, you can pull these new updates as they become available to merge into your fork. You can also explore the Product APIs yourself by using a combination of this collection and the developer tools network console in your browser while in Domo. You can learn more about the developer tools in Google Chrome here.
Setup
Authentication
Authenticating to the Product APIs is achieved with an access token. This access token must be sent with every API request as the value to the header X-DOMO-Developer-Token. You can learn more about creating and managing access tokens here. In this collection, you can update the value of the variable X-DOMO-Developer-Token to have it included properly in your requests. You can do this by adding the access token to your Postman Vault (recommended), setting the value of the variable directly under the variables tab in this collection, or by creating an environment variable.
Instance
You must also set the value of the variable instance to properly ping your environment with this collection. You can find the value of instance by visiting your Domo environment in your browser, and copying the URL part between https:// and .domo.com. You can either update the variable directly under the variables tab in this collection or by creating an environment variable to overwrite it.
Fork
To use the collection, you will need to fork it so you have a version saved to your own Postman account and workspace. Forking allows you to then modify the collection as you see fit, including saving responses as examples, adding specific IDs relevant to your environment, etc. As I update this collection over time, you can pull the updates from this main collection to your fork, and merge them how you see fit with any modifications you've made.
Help
I've tried my best to document each endpoint using Postman's new types feature as well as some written documentation. I plan to further the documentation over time. If you have questions or need additional help, the Domo Community Forum and Domo User Group Slack are great resources. You can also send me a DM on the Domo User Group Slack.
Format
The folders in this collection are ordered alphabetically. The folders are named according to how they are referenced in the API endpoint. Sometimes, these terms don't match what you see in Domo. In those cases, I have added parentheses following the name that contain the common term used in the Domo user interface e.g., Pages (Dashboards).
Within each folder, endpoints are ordered top to bottom by the following categories, then by relevance within those:
Subfolders
List/Search
Get
Operation (e.g., Share, Run, etc.)
Create
Update
Delete

