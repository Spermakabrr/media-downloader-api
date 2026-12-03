import json
import os
import shutil
import subprocess
import tempfile
from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

app = FastAPI(title="Media Downloader API")

COOKIES_JSON = r"""[
  {
    "domain": ".youtube.com",
    "expirationDate": 1830167489.413617,
    "hostOnly": false,
    "httpOnly": false,
    "name": "__Secure-1PAPISID",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "F57cFXrT70WgbI_4/ASEepMRTM8v4jz4K9",
    "id": 1
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1830167489.415207,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-1PSID",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "g.a000FQkmcQcFQZJqfX58C4dmfAptWoAfo7ugZPG20As42RAXprTxlnota5pilHa-GnQmMPd50gACgYKAU0SARMSFQHGX2Missa_hxcSCzvlWu4Ld1UskhoVAUF8yKqM1Zkfaj3bjRt7nlWPSQf_0076",
    "id": 2
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1827861078.454264,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-1PSIDCC",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "APD_SKEB9JSghAJNF_lIlgBYCuEmf7st1-LH8G8CJQ1gZzkqZm21lkSWPG_tsg1yZWGd4yoJ1co",
    "id": 3
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1796325678.453773,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-1PSIDRTS",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "sidts-CjcBnJZzato9mKk5PeM3UqyQkev_0MihJwCOjvYoZ4pqXQAE6ndvhA_bRGKPyFZYq9K-48-RdtlBEAA",
    "id": 4
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1827861078.453516,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-1PSIDTS",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "sidts-CjcBnJZzato9mKk5PeM3UqyQkev_0MihJwCOjvYoZ4pqXQAE6ndvhA_bRGKPyFZYq9K-48-RdtlBEAA",
    "id": 5
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1830167489.413869,
    "hostOnly": false,
    "httpOnly": false,
    "name": "__Secure-3PAPISID",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "F57cFXrT70WgbI_4/ASEepMRTM8v4jz4K9",
    "id": 6
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1830167489.41541,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-3PSID",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "g.a000FQkmcQcFQZJqfX58C4dmfAptWoAfo7ugZPG20As42RAXprTxNbrXw6nODzO1rg5GMVWgowACgYKAXASARMSFQHGX2Mibvqu036tC6w-yVqdvTSfXRoVAUF8yKpszejni46hAXc41ZjXCwEp0076",
    "id": 7
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1827861078.454367,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-3PSIDCC",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "APD_SKGzZ_tqAVz9AvkyZLQJ-VEKjlhSMj5LpfoZFbrMM8qP2TUuXmp1BZgXLJzAwbGiMa4eYA",
    "id": 8
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1796325678.454025,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-3PSIDRTS",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "sidts-CjcBnJZzato9mKk5PeM3UqyQkev_0MihJwCOjvYoZ4pqXQAE6ndvhA_bRGKPyFZYq9K-48-RdtlBEAA",
    "id": 9
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1827861078.453904,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-3PSIDTS",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "sidts-CjcBnJZzato9mKk5PeM3UqyQkev_0MihJwCOjvYoZ4pqXQAE6ndvhA_bRGKPyFZYq9K-48-RdtlBEAA",
    "id": 10
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1806570259.704089,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-BUCKET",
    "path": "/",
    "sameSite": "lax",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CDg",
    "id": 11
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804871105.309022,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://discord.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "COr8_fSB2fqeAhCTiZiNheyWAxiTiZiNheyWAw%3D%3D",
    "id": 12
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804875424.340639,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://nvidia.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CJCf8d746d3JUxCwxc-YleyWAxiwxc-YleyWAw%3D%3D",
    "id": 13
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804943008.103506,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://google.com.ua"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CNvLoqPIqfz97gEQ7sP2-pDulgMY8MOH-5DulgM%3D",
    "id": 14
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1805397684.654409,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://lootlabs.gg"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "COepy-PbmvftDxCQttiCuPiWAxjVoerhrvuWAw%3D%3D",
    "id": 15
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1805633645.918193,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://facepunch.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CKiax6_yod6LVxDJppjknYKXAxjJppjknYKXAw%3D%3D",
    "id": 16
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807026987.188058,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://steamcommunity.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CIeWkZ6Np86wpQEQ2Pbt7vf1lgMYvIjvseSqlwM%3D",
    "id": 17
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807735099.835596,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://zerody.one"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CLGa8e7qpp2ZoQEQk4DCl7K_lwMY8badqLK_lwM%3D",
    "id": 18
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807735830.660257,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://streamlabs.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CKr3-uOox4fxwAEQlOHbhLW_lwMYlOHbhLW_lwM%3D",
    "id": 19
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807984518.294888,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://ytcut.org"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "COOF77LArP-cMRDJxOuv08aXAxi95J6808aXAw%3D%3D",
    "id": 20
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1808213026.823148,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://turboscribe.ai"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CKbn6-ev0Nf8nwEQ6byn3abNlwMYgMS53abNlwM%3D",
    "id": 21
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1808332513.372202,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://google.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CIzu8MW554TekAEQmZTdgMqOlwMY37ic7ePQlwM%3D",
    "id": 22
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811430426.67557,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://bing.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CKKsqu34haXKNhDHvb_mve6WAxjMw_-8-KqYAw%3D%3D",
    "id": 23
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811502746.397329,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://hatemods.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CPC5-PDGzIyk0wEQovXG8IWtmAMYgODe8YWtmAM%3D",
    "id": 24
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811776190.623064,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://checkio.org"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "COu56vuy4ZjOQxDa08LGgLWYAxja08LGgLWYAw%3D%3D",
    "id": 25
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811875159.473713,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-ROLLOUT_TOKEN",
    "partitionKey": {
      "hasCrossSiteAncestor": false,
      "topLevelSite": "https://youtube.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CIiemNHMivLCvgEQ_5jtmpXslgMY3JbCnvG3mAM%3D",
    "id": 26
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804871105.308698,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://discord.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "21.YT=dC1InOVnc1oaEtVpPFvVaSho6biXOElYMw5CPWFAEjaWT4RxMpZ2aYmslKtTpX8coUjGNDfudXH8UuDq1JD7yiG2-RlHKTthGecZS456egd82hq95sIuAu2fCinZ2eEjdJ7e_Dc8axmxoNfCRUt1-JSyLyX9GF_f4lnIpSrc88dRBGv1R0n5-9CBFQhaEUvGptoR3f3EtIuynIdzHKv-heJZg8VQai_cL05TWadDnMyMW5gunw0bAlXwrNcip1Z6B0IBC6QLA28xAT0WLjKb5OPtAP11jRouWa0-tI_qV3-DT6cUubDH_MAdYHbRYpnBAgDexuPb1fbmkg7nrmMqdQ",
    "id": 27
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804875424.340367,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://nvidia.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "21.YT=KFKRxMLuijfRXOILp8tHtvLAvNZ3FLb2beHIYJR5Cy_G9MEvkE8c0vqUUZJMv8xxRK8UI350nalMJ-Wt2dtJTggMxqKN1wJxo7-1jUoxy6TooZFGcvYEKy5knMD84sSLtnWX9HXdpXD3HYwguITGDRK4CTCOgOSI5FpdNcrByw5IAEzEXlt_b6nQx-qE92FHPiMbk3cyvKuTvyiCmCqOrtUrrnzA_zeo2YOPw-Fv1f3bj8skFtBSn8CWxpcCOmSUArxuW8txwd_TGAnAdnJji0kvkcCMtKSciwT-InSeMJoeMRfMpgf3B9fWwPXXoG37Rwp2FGCt-nl3LTrSnt0e6g",
    "id": 28
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804943008.103165,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://google.com.ua"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "21.YT=QtUxaDLvQQuA0US_ZjQNB_77OPVsGBITCUj7MvRGiHeuL-VaWkpdl_9KBVCYOrvOXjmdaEEsBEOF7IUMflPOMY6zooHq1sFScRrVA2HicTNpXvdz9AJk_NlyKdhetS6ajgWdhF7XmpPec33jeQaexxfGj1Enl5d3GW1d1mLGCi5qx6WPHa86RkcV5c-nde8UJ59qdqJ5OwmvRBaGk_ogO6-V-XuvZEC_DsKgX0XDuwg2uEmxGO3x_ZCa24kmBss3YYjrDPLI2Fw44PfzN3qDYd-QcjB3nKZw64NhDlaq4tvORNUQmQ9ynm1PYAE2vqeWs2hepLFaCiGLqeYIRDUXJA",
    "id": 29
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1805397684.653869,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://lootlabs.gg"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "21.YT=R4CP567Jz-jVu_uhKnxjCXG2BuNXmCbLy1G8J202IA9mTPKQSZX7pL8T4WVQodK7pj6fSePISDGnLWywCj4DQHVUs2m1uFZYr3sOUY5draSl5yFQaOiq5ZyewW4UnI22qZqsbX2OQo5hRaLWKgOAfN4PtRLkIXYmq91HFPzedRrPquQUWPf9nDg2J-WkgpJQsaG30Kx9DMBHf-GXqTpb2UksuTefoKrWB4Z3CyZ6Y6UM3DIKyjzGF62gFgn4fWniraTsSvZbgNsYr9gRMhNNO0AP2Idhu-J4ceTc_y9_D0OuPQ52Zd5QHsSJhBcCm3JzOvZbla4CRWZd3wkvmfKQeg",
    "id": 30
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1805633645.917643,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://facepunch.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "21.YT=iDiq25914jajudGn67fLGffhVIP0f51NC6dBWvI8Hhkwu9CVrU0ecxAGRoWYSxDxH5WM-1aYd1chNY-QKWjBKSXnkmxG3LDbPW3o1gQ-GCUWWbjDjp2pSdXGizZloBPzedPDXKPegZQ6VsIYmV5AXwLC0OdefVGWmVVyYU6yX-ijJDYvTA0jyAPZpwgt6JCuhCrJgzhKtLY-AweCS9qst2dZ3wBJ8Gl_dDsUHx2xG8gA8Q85uKSeEsXb2yPXT9bUQaBQyk0sAYgXdjSIBPMiprN3_qcOtuTqqhEl9McdESOTftSQseIGAHrQhns6vntuEdAMSwga2Dhb1J5WQ6j94g",
    "id": 31
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807026987.187648,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://steamcommunity.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "22.YT=DDaldkamPT06Ojd8LUFNtkcdD1Haq-QyPMFJifsZo2RlwuHsQwlzADOGW2eHRCP7FVISKgzihbxwATbCXxn0_pqRgPqWXc4LKA6vI7q_jLVUkItcmdHqDsiGSfFJIucpIQsy3TH74SP5rt6-rbMaps0oMMOIfQP7aDU6Eg3EOZYS3DvV4APB3prcyYatQyQQt6apkfNgK7UWKgy5G8-fA0qxwhAknaE38P23BVwfY-vTHLgkl0t5Aoy53jXSWzzH-0reW03LL_78Erwew0egXR_QOocTY2r--qgOzx4-mUp2IOggdhnzywpuO3SsPpI1GJqxB-Xz5_qvtX7yDZXJeA",
    "id": 32
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807735064.834838,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://zerody.one"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CuIBCAUSlAEB8QZuZuGrV9Nma3d6o4NQVHIBbLepeyYGNmeiEOddXSlVV30ch88sg9_qjuAE7yk5c6WXSfi-fAxc6gUHbqI_VnQMnrw--l5v_i9kXH6JuwHt6unBZ-l3dVbUPrPGKwqufcrSpMJB0M-QkL-YvGUyeHZnWFu4-anxgSP61yTNPjJTa5setGxU1HM41_z-aIpXZUIjKAUyRQHeqZ1P7XvP_e8bOogHO1lE1ZcaWNDsqr2murQ5TDgQKD9LD2mqfwowflpdfnZxnUd5F9fxCBZMmLsZyxrICMnqguxyDw",
    "id": 33
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807735830.659802,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://streamlabs.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CuIBCAUSlAEB8QZuZsPRmc_WvHefhu4o7q_wVVkUtxFn2KGgoXE4V3U8ytMUJfaw_FFJ1n9zyMRoF2sgFJ3HhC2CDfCUxNk2rE2mJHuDyA0diD24Vf5eCk3suC1bndJGcquPpAjilQzsfEsdIP9Dq8BjL38aALUmPByhHFaCG9yXIVnctu2wx_RjG9CisSes0baEy05OWYAgeeuFKAUyRQHeqZ1PPnNKpUVo0US6CIu5OQ4dYPVs7g0eEYcud3eTKcJxNo74MR9sQebPZbmtTQPbhcBiRrsxRM8XyWNxwCpTIJefDQ",
    "id": 34
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807984492.294262,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://ytcut.org"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CuIBCAUSlAEB8QZuZuuh78wEGAYI2F3FM-_XhBcV-GmDObSED-k42gmbqkVigSaVSLWhBWt-a289g3JP7n8VRQhqxz8DDjCqeb-McOFqnwq2lGGg8t7pim5kGV3tyS-TaCN2MmNekaYJYR9LVasfjgM9JUg6-kaqL4EAVcjnbp9nEsWV7i5Dq80fgRvWIWeo1icr8oYSQ7lJp9YIKAUyRQHeqZ1POLOJz3JoJ-B9zV28dKm1--O01WMhCM-q4pWQSLgh3rYHQJhfHJEHBQLAM5jjdNy2zj5IciV3y2L7ELjtRV4dDA",
    "id": 35
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1808213026.822328,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://turboscribe.ai"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CtsBCAUSjQEB8QZuZkSu-MRowH5GLkdxIcrGk0i4yPPaAYkWtRbOXFzjvZ8vAebrUcmi1EWsBYOYveAkD2G3cGXthuXwSGDLkk69flCkCscOX3GvpgmgdpMtDwhwqHF8dgJP5FSSB0KkRAfwp90vDsUH58yMhqCJvPMBsgfOMHRKSpcppMALmHDL8DGmX05QSNwOxXEoBTJFAd6pnU9aqwbkbKuH-AJ_4od7STj8kwdgwymohJrLMBm3X4RIrGyScKayW0gJ_9Zg204VkyfIt8pAcNNAnvGENvRW0bcB",
    "id": 36
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1808332513.371436,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://google.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CuwBCAUSngEB8QZuZt6wDpCvo8E5ehqI6sLYRYktPDnqonCWyfB9Nw9hp4d9oDyPrAYo5Y_-hMYP1p19UofIA3I8bhqiZ6FZ3JC8cbqnInPs60sBhNX3JwCJ4eyUQRH6ZiSRM3e9KhNoI4wIBHS4YvmVm9B0oJgRO_P1y8D7hQ2nIXOFs0H3HtX47lX5j4aclJf5dmFvHLnzHkv10MR_W0uqCxd5IigFMkUB3qmdTweFltKxh69Jja0WuIwN_OEO8mZvmPKHm2FhHQtSM9aG0_b3_ZXVOU4j7BttyCO4ViC6OlpRc-TMgQuWGY-hgw4",
    "id": 37
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811430426.675175,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://bing.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "Cu0BCAUSnwEBDB6PDFAzEUIvq15Sd4Y00JzFrXY2HtHPoJ05cHY-eSHCtc2Yoqo_V5_lcdIn5R-FjJN1xh2YT5w_IJcMcvyxkBjaDSOeS5YynOo9W5GEP07gZEcUeRmwJTvwN4UZ6c_XgtUbYCx9vtvaL4J1LLTdVSANEuAfayFuaz-BFAjW5b_XBqx-47wfYDNarNoXblTh5UiO3-C3-bYvLqVd-HEoBTJFARxY9WpuKnYhFyglsquRRIzo1qn5zDlP1jGWedkI3ED9MXU2o3bWnhNa7cGsPIcaih2u4E8FlNSoQfDsd6PB-atBvKcB",
    "id": 38
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811502743.397127,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://hatemods.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CtoBCAUSjAEBDB6PDDZ0MEtzDJKIBbYTlCu77WCPqmK-LzMOlaJf9Y-eCn0Ydl_2GaPmAbxP28xVBvdb-EeTUXiFE_YoJx54-fkiHGA2CIlEhDXEiXXaEV24r0T4J_EnfkmwbviusZRJHxAJnMJOgH2kQyFYhIBFlnoFFdXhRw0yY3OPEuEmdS8kUmQbrkRek4RGTCgFMkUBHFj1ai5fxSi8mpkA_r2FJ2hTx4X_zqP6RX0kOonlAWRwkX5zgaJun5zP-h15yU0frYWQJcAnitrUJLlO35T5DzxAXA4",
    "id": 39
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811776190.622354,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://checkio.org"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CtoBCAUSjAEBDB6PDO4UMiEXSrizJ5CvnFVcRCG1qW7oBNy27fc6nR_2RIvwgyL3ikb7nwphDoRFCRKtGiWmxFSLVNuNoR5vFZWtBQJoZdJW9FjJ-Aiobx9dpuZ6UxhqTRKcVKbaS0KjpE1rooXxsiRJKGRZt5EqN9qtYtMOsEbs6HCrKOgHKGoK-0wfOcbuhK8agygFMkUBHFj1aoU3kOcwZXMR94hHJfKTs6pPoMI6--f45ic-CyaZKMxJ-I-y1a9K0PxlzpS_nAmBWWRfn0HPIX47f1BKDXV-YgY",
    "id": 40
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811875159.473299,
    "hostOnly": false,
    "httpOnly": true,
    "name": "__Secure-YNID",
    "partitionKey": {
      "hasCrossSiteAncestor": false,
      "topLevelSite": "https://youtube.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CvMBCAUSpQEBDB6PDKOnirJ1mQac33sh30DfmDQnhEwlMGGvCn1Oqrqb1DfqOFU6MFF56DkN_cTOKpxwRU6Vwb9Fj1hTFEbCsmZt_ltMTZdMAc3ZfaId7aaDnaMJQLnBdQIrAudtdh7Kfhm-ervlq8K1jLJCNZIfK87-YfCVTOOpmpD78pUuVk7Bw2bUUnnzMy6n1FWdAxn0LdlPDtCLGYmJuelSQO6uEIJ72GAoBTJFARxY9Wq6V_oNC4TEoBeIM45lJntKseYwudhnodWlkmj_HgKI1gY5L8pt61jA5rNEJYWZImNkPcOOSoGUWo7glELOeKID",
    "id": 41
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1830167489.412947,
    "hostOnly": false,
    "httpOnly": false,
    "name": "APISID",
    "path": "/",
    "sameSite": "unspecified",
    "secure": false,
    "session": false,
    "storeId": "0",
    "value": "_eMLlsJpYWqO9IWA/ACdrwckU-qfT79qUR",
    "id": 42
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1796325410,
    "hostOnly": false,
    "httpOnly": false,
    "name": "CONSISTENCY",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "AIudn8obNLH3BCHjUdq9By0YYtDZjpZZO8euVgXuEjGbltoLKRn6xFnQVppH1VX2kbOT4YEcH9igROW46qVeqU6AJTK1E3SY5El5SoUuhVQwdYUkU-S31IGwC3I",
    "id": 43
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1830167489.412229,
    "hostOnly": false,
    "httpOnly": true,
    "name": "HSID",
    "path": "/",
    "sameSite": "unspecified",
    "secure": false,
    "session": false,
    "storeId": "0",
    "value": "A0pPLvxM3KvaJU7u2",
    "id": 44
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1826991577.444211,
    "hostOnly": false,
    "httpOnly": true,
    "name": "LOGIN_INFO",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "AFmmF2swRAIgIk-R-SqL_8wVUdkjMpQaOoX2ty1zQmJnh4VdEvLEdykCIHUZt6TtSkOtyeC-u7yveKdyWmlP6GI3-2upvRVMuqgT:QUQ3MjNmeFhfNjRvV0s2VUg3Y016LVN0Z3JPRnJGWUQwbEVYQkswTlRWcEZxNHR3R0ZOdHg4eHd3eHNlNlg4dDFxaEtuZFFUdTZZN2JqMHRLM0t3Tmpobm15WGd3RDVJYzZkWmI2anE3ZDJqdmVOaU5xSkhDdWZESDhrSlN4cVk3Tkc5X09hVVJnOTUzbXgyNzR0cEpuZ1NMNmFiRHh5T1Fn",
    "id": 45
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1812136278.337188,
    "hostOnly": false,
    "httpOnly": true,
    "name": "NID",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CoMCCAEStQEBM9Agl8IaQiPNHZSG3elDNkm0de4i2Bh9xiW0txc7Fei6doAG1hBZW0Q75Vd_0ozs8LD5QmdOJhY6AZlWixpoGSjCR9ODIddtRWB1H2FyBJc67ugjZ0rcD-Um3IlIZw_lacRMlCG2BmfYxjUbNs7-M0OrxVwwEEH26H8yAk4A7bz3wTBcA2VZCn4B3APd-nmBaNMoi_x71JztiXUfwDxpD-SeAM4lVFhUcFduMA6kBOpqT1PVKAEyRQFwSkLPYO76bDqnt8O3WCiJjiGOz7l08GhzxgqeSrTIWpOEZXj1sSS_i2vh5-G5lBaZ-urNTO38WyvN0wBnhQfv4_jyCQ",
    "id": 46
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1830884595.280506,
    "hostOnly": false,
    "httpOnly": false,
    "name": "PREF",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "tz=Europe.Kiev&f7=100",
    "id": 47
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1830167489.41331,
    "hostOnly": false,
    "httpOnly": false,
    "name": "SAPISID",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "F57cFXrT70WgbI_4/ASEepMRTM8v4jz4K9",
    "id": 48
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1830167489.414918,
    "hostOnly": false,
    "httpOnly": false,
    "name": "SID",
    "path": "/",
    "sameSite": "unspecified",
    "secure": false,
    "session": false,
    "storeId": "0",
    "value": "g.a000FQkmcQcFQZJqfX58C4dmfAptWoAfo7ugZPG20As42RAXprTxnphV07azLIn4Ots9WKt_JgACgYKAfcSARMSFQHGX2MirV0_Gp0e3sreb8tncn06BRoVAUF8yKpqK9KUiPz5RMjdKKR_n4Ok0076",
    "id": 49
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1827861078.454121,
    "hostOnly": false,
    "httpOnly": false,
    "name": "SIDCC",
    "path": "/",
    "sameSite": "unspecified",
    "secure": false,
    "session": false,
    "storeId": "0",
    "value": "APD_SKGUhHbU8bEYJSZET5lpBqoTqU1GADC2pfGzvX26PZ1izaCAYMnfHvRRU2GCCGxMwDYjrg",
    "id": 50
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1830167489.412638,
    "hostOnly": false,
    "httpOnly": true,
    "name": "SSID",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "AFY9fms925bYVsYIA",
    "id": 51
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804871105.308892,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://discord.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "nv2zbhiRdtc",
    "id": 52
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804875424.340551,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://nvidia.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "sFWtBAlR-nE",
    "id": 53
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811876593.641256,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": false,
      "topLevelSite": "https://youtube.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "IP1bFooGxfU",
    "id": 54
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804943008.103359,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://google.com.ua"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "bpa0sM7fV1c",
    "id": 55
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811444719.048641,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://bing.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "cwCOnibDBtM",
    "id": 56
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1805211153.911973,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://steamcommunity.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "C__hV_aBqXg",
    "id": 57
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1805397751.329883,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://lootlabs.gg"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "rExJ2CBYnqI",
    "id": 58
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1805633645.917998,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://facepunch.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "VQp8JpOOnLM",
    "id": 59
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1808332956.594013,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://google.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "08rDKfj6lS8",
    "id": 60
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807735099.835134,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://zerody.one"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "w0n6Mz8QB58",
    "id": 61
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807735830.660531,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://streamlabs.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "HR5ywKIESpw",
    "id": 62
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807984767.886332,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://ytcut.org"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "EaNXLSVgC6Y",
    "id": 63
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1808213026.822711,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://turboscribe.ai"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "5UAmzYrb2Pc",
    "id": 64
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811502743.943498,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://hatemods.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "Na6gSbL946A",
    "id": 65
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811776190.623478,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_INFO1_LIVE",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://checkio.org"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "zp4KfxPU4HA",
    "id": 66
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804871105.308945,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://discord.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgKQ%3D%3D",
    "id": 67
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804875424.340593,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://nvidia.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgWA%3D%3D",
    "id": 68
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811876593.641537,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": false,
      "topLevelSite": "https://youtube.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgDQ%3D%3D",
    "id": 69
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1804943008.103432,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://google.com.ua"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgPQ%3D%3D",
    "id": 70
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811444719.048704,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://bing.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgVA%3D%3D",
    "id": 71
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1805211153.912056,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://steamcommunity.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgIQ%3D%3D",
    "id": 72
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1805397751.33002,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://lootlabs.gg"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgYw%3D%3D",
    "id": 73
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1805633645.918084,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://facepunch.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgYA%3D%3D",
    "id": 74
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1808332956.594374,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://google.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgDg%3D%3D",
    "id": 75
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807735099.835397,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://zerody.one"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgDw%3D%3D",
    "id": 76
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807735830.660739,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://streamlabs.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgVg%3D%3D",
    "id": 77
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1807984767.88653,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://ytcut.org"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgRQ%3D%3D",
    "id": 78
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1808213026.822919,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://turboscribe.ai"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgFg%3D%3D",
    "id": 79
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811502743.943533,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://hatemods.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgNA%3D%3D",
    "id": 80
  },
  {
    "domain": ".youtube.com",
    "expirationDate": 1811776190.62369,
    "hostOnly": false,
    "httpOnly": true,
    "name": "VISITOR_PRIVACY_METADATA",
    "partitionKey": {
      "hasCrossSiteAncestor": true,
      "topLevelSite": "https://checkio.org"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "CgJVQRIEGgAgRg%3D%3D",
    "id": 81
  },
  {
    "domain": ".youtube.com",
    "hostOnly": false,
    "httpOnly": true,
    "name": "YSC",
    "partitionKey": {
      "hasCrossSiteAncestor": false,
      "topLevelSite": "https://youtube.com"
    },
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": true,
    "storeId": "0",
    "value": "FUcXTDVkSoY",
    "id": 82
  }
]"""

COOKIES_PATH = "/tmp/yt_cookies.txt"
PROXY_URL = os.getenv("PROXY_URL", "").strip()


def json_cookies_to_netscape(raw_json: str) -> str:
    items = json.loads(raw_json)
    lines = [
        "# Netscape HTTP Cookie File",
        "# https://curl.haxx.se/rfc/cookie_spec.html",
        "# This is a generated file! Do not edit.",
        "",
    ]
    for item in items:
        if not isinstance(item, dict):
            continue
        domain = str(item.get("domain", "")).strip()
        name = str(item.get("name", "")).strip()
        value = str(item.get("value", "")).strip()
        if not domain or not name:
            continue

        host_only = bool(item.get("hostOnly", not domain.startswith(".")))
        flag = "FALSE" if host_only else "TRUE"
        path = str(item.get("path", "/")).strip() or "/"
        secure = "TRUE" if bool(item.get("secure", False)) else "FALSE"

        if bool(item.get("session", False)) or "expirationDate" not in item:
            expires = "0"
        else:
            try:
                expires = str(int(float(item["expirationDate"])))
            except (TypeError, ValueError):
                expires = "0"

        lines.append(f"{domain}\t{flag}\t{path}\t{secure}\t{expires}\t{name}\t{value}")

    return "\n".join(lines) + "\n"


def ensure_cookies_file() -> str | None:
    content = COOKIES_JSON.strip()
    if not content:
        return None
    try:
        netscape_text = json_cookies_to_netscape(content)
        with open(COOKIES_PATH, "w", encoding="utf-8", newline="\n") as f:
            f.write(netscape_text)
        return COOKIES_PATH
    except Exception:
        return None


def cleanup_dir(path: str):
    try:
        shutil.rmtree(path, ignore_errors=True)
    except Exception:
        pass


def build_format_candidates(mode: str) -> list[str]:
    if mode == "audio":
        return ["bestaudio/best", "best"]
    height_map = {
        "1080p": "1080",
        "720p": "720",
        "480p": "480",
    }
    max_h = height_map.get(mode, "720")
    return [
        f"bestvideo[height<={max_h}][ext=mp4]+bestaudio[ext=m4a]/best[height<={max_h}][ext=mp4]",
        f"bestvideo[height<={max_h}]+bestaudio/best[height<={max_h}]",
        "bestvideo+bestaudio/best",
        "best",
    ]


def run_yt_dlp(
    url: str,
    mode: str,
    output_template: str,
    cookies_file: str | None,
    client_name: str,
    fmt: str,
) -> subprocess.CompletedProcess:
    cmd = [
        "yt-dlp",
        "--no-playlist",
        "--no-warnings",
        "--geo-bypass",
        "--extractor-args",
        f"youtube:player_client={client_name}",
        "-o",
        output_template,
    ]
    if PROXY_URL:
        cmd += ["--proxy", PROXY_URL]
    if cookies_file:
        cmd += ["--cookies", cookies_file]

    if mode == "audio":
        cmd += [
            "-f",
            fmt,
            "-x",
            "--audio-format",
            "mp3",
            "--audio-quality",
            "192K",
            url,
        ]
    else:
        cmd += [
            "-f",
            fmt,
            "--merge-output-format",
            "mp4",
            url,
        ]

    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=120,
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/download")
def download_media(
    background_tasks: BackgroundTasks,
    url: str = Query(..., description="Media URL"),
    mode: str = Query("720p", description="1080p, 720p, 480p or audio"),
):
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Invalid URL")

    tmp_dir = tempfile.mkdtemp(prefix="dl_")
    output_template = os.path.join(tmp_dir, "media.%(ext)s")
    cookies_file = ensure_cookies_file()

    clients = ["android", "ios", "web", "tv_embedded"]
    formats = build_format_candidates(mode)

    last_error = "yt-dlp failed"
    downloaded = False

    try:
        for client_name in clients:
            for fmt in formats:
                for f in os.listdir(tmp_dir):
                    try:
                        os.remove(os.path.join(tmp_dir, f))
                    except OSError:
                        pass

                proc = run_yt_dlp(
                    url=url,
                    mode=mode,
                    output_template=output_template,
                    cookies_file=cookies_file,
                    client_name=client_name,
                    fmt=fmt,
                )
                if proc.returncode == 0:
                    files = [
                        os.path.join(tmp_dir, f)
                        for f in os.listdir(tmp_dir)
                        if os.path.isfile(os.path.join(tmp_dir, f))
                    ]
                    if files:
                        downloaded = True
                        break
                else:
                    last_error = (proc.stderr or proc.stdout or last_error).strip()
            if downloaded:
                break

        if not downloaded:
            raise HTTPException(status_code=500, detail=last_error[-500:])

        files = [
            os.path.join(tmp_dir, f)
            for f in os.listdir(tmp_dir)
            if os.path.isfile(os.path.join(tmp_dir, f))
        ]
        target_file = max(files, key=os.path.getsize)
        background_tasks.add_task(cleanup_dir, tmp_dir)

        if mode == "audio":
            return FileResponse(
                path=target_file,
                media_type="audio/mpeg",
                filename="audio.mp3",
            )

        return FileResponse(
            path=target_file,
            media_type="video/mp4",
            filename="video.mp4",
        )

    except subprocess.TimeoutExpired:
        cleanup_dir(tmp_dir)
        raise HTTPException(status_code=504, detail="Download timed out")
    except HTTPException:
        cleanup_dir(tmp_dir)
        raise
    except Exception as e:
        cleanup_dir(tmp_dir)
        raise HTTPException(status_code=500, detail=str(e))
