# Restful-Booker API Dokümantasyonu – Anlık Görüntü (salt okunur kopya)

> Bu dosya `apidoc_ham/api_data.json` dosyasından **mekanik olarak** (alan alan, yorum eklenmeden) üretilmiştir.
> Metinler dokümandaki İngilizce orijinal ifadelerdir. Kaynak, erişim tarihi ve sürüm bilgisi için `KAYNAK.md` dosyasına bakın.
> `Opsiyonel` sütunu apiDoc verisindeki `optional` alanını gösterir (`Hayır` = dokümanda zorunlu gösteriliyor).

Proje: **Restful-booker** · apiDoc proje sürümü: `1.0.0` · üretim zamanı (generator.time): `2025-06-11T20:24:26.733Z` · apiDoc `0.25.0`

## İçindekiler

- [HealthCheck](#ping) – `GET /ping`
- [CreateToken](#createtoken) – `POST /auth`
- [GetBookingIds](#getbookings) – `GET /booking`
- [GetBooking](#getbooking) – `GET /booking/:id`
- [CreateBooking](#createbooking) – `POST /booking`
- [UpdateBooking](#updatebooking) – `PUT /booking/:id`
- [PartialUpdateBooking](#partialupdatebooking) – `PATCH /booking/:id`
- [DeleteBooking](#deletebooking) – `DELETE /booking/1`

---

<a id="ping"></a>
## HealthCheck  (`GET /ping`)

- apiDoc adı: `Ping` · grup: `Ping`
- Açıklama: A simple health check endpoint to confirm whether the API is up and running.

### Başarılı yanıt – Success 200

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `OK` | String | Hayır |  | Default HTTP 201 response |

**Başarılı yanıt örneği – Response:**

```json
HTTP/1.1 201 Created
```

*Hata yanıtı (`@apiError`) tanımlanmamış.*

**Örnek istek – Ping server:**

```bash
curl -i https://restful-booker.herokuapp.com/ping
```

---

<a id="createtoken"></a>
## CreateToken  (`POST /auth`)

- apiDoc adı: `CreateToken` · grup: `Auth`
- Açıklama: Creates a new auth token to use for access to the PUT and DELETE /booking

### Header – Header

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `Content-Type` | string | Hayır | `application/json` | Sets the format of payload you are sending |

### Parametreler – Request body

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `username` | String | Hayır | `admin` | Username for authentication |
| `password` | String | Hayır | `password123` | Password for authentication |

### Başarılı yanıt – Success 200

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `token` | String | Hayır |  | Token to use in future requests |

**Başarılı yanıt örneği – Response:**

```json
HTTP/1.1 200 OK

{
    "token": "abc123"
}
```

*Hata yanıtı (`@apiError`) tanımlanmamış.*

**Örnek istek – Example 1:**

```bash
curl -X POST \
  https://restful-booker.herokuapp.com/auth \
  -H 'Content-Type: application/json' \
  -d '{
    "username" : "admin",
    "password" : "password123"
}'
```

---

<a id="getbookings"></a>
## GetBookingIds  (`GET /booking`)

- apiDoc adı: `GetBookings` · grup: `Booking`
- Açıklama: Returns the ids of all the bookings that exist within the API. Can take optional query strings to search and return a subset of booking ids.

### Parametreler – Parameter

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `firstname` | String | Evet |  | Return bookings with a specific firstname |
| `lastname` | String | Evet |  | Return bookings with a specific lastname |
| `checkin` | date | Evet |  | Return bookings that have a checkin date greater than or equal to the set checkin date. Format must be CCYY-MM-DD |
| `checkout` | date | Evet |  | Return bookings that have a checkout date greater than or equal to the set checkout date. Format must be CCYY-MM-DD |

### Başarılı yanıt – Success 200

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `object` | object[] | Hayır |  | Array of objects that contain unique booking IDs |
| `object.bookingid` | number | Hayır |  | ID of a specific booking that matches search criteria |

**Başarılı yanıt örneği – Response:**

```json
HTTP/1.1 200 OK

[
  {
    "bookingid": 1
  },
  {
    "bookingid": 2
  },
  {
    "bookingid": 3
  },
  {
    "bookingid": 4
  }
]
```

*Hata yanıtı (`@apiError`) tanımlanmamış.*

**Örnek istek – Example 1 (All IDs):**

```bash
curl -i https://restful-booker.herokuapp.com/booking
```

**Örnek istek – Example 2 (Filter by name):**

```bash
curl -i https://restful-booker.herokuapp.com/booking?firstname=sally&lastname=brown
```

**Örnek istek – Example 3 (Filter by checkin/checkout date):**

```bash
curl -i https://restful-booker.herokuapp.com/booking?checkin=2014-03-13&checkout=2014-05-21
```

---

<a id="getbooking"></a>
## GetBooking  (`GET /booking/:id`)

- apiDoc adı: `GetBooking` · grup: `Booking`
- Açıklama: Returns a specific booking based upon the booking id provided

### Header – Header

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `Accept` | string | Hayır | `application/json` | Sets what format the response body is returned in. Can be application/json or application/xml |

### Parametreler – Url Parameter

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `id` | String | Hayır |  | The id of the booking you would like to retrieve |

### Başarılı yanıt – Success 200

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `firstname` | String | Hayır |  | Firstname for the guest who made the booking |
| `lastname` | String | Hayır |  | Lastname for the guest who made the booking |
| `totalprice` | Number | Hayır |  | The total price for the booking |
| `depositpaid` | Boolean | Hayır |  | Whether the deposit has been paid or not |
| `bookingdates` | Object | Hayır |  | Sub-object that contains the checkin and checkout dates |
| `bookingdates.checkin` | Date | Hayır |  | Date the guest is checking in |
| `bookingdates.checkout` | Date | Hayır |  | Date the guest is checking out |
| `additionalneeds` | String | Hayır |  | Any other needs the guest has |

**Başarılı yanıt örneği – JSON Response:**

```json
HTTP/1.1 200 OK

{
    "firstname": "Sally",
    "lastname": "Brown",
    "totalprice": 111,
    "depositpaid": true,
    "bookingdates": {
        "checkin": "2013-02-23",
        "checkout": "2014-10-23"
    },
    "additionalneeds": "Breakfast"
}
```

**Başarılı yanıt örneği – XML Response:**

```xml
HTTP/1.1 200 OK

<booking>
    <firstname>Sally</firstname>
    <lastname>Brown</lastname>
    <totalprice>111</totalprice>
    <depositpaid>true</depositpaid>
    <bookingdates>
        <checkin>2013-02-23</checkin>
        <checkout>2014-10-23</checkout>
    </bookingdates>
    <additionalneeds>Breakfast</additionalneeds>
</booking>
```

**Başarılı yanıt örneği – URL Response:**

```url
HTTP/1.1 200 OK

firstname=Jim&lastname=Brown&totalprice=111&depositpaid=true&bookingdates%5Bcheckin%5D=2018-01-01&bookingdates%5Bcheckout%5D=2019-01-01
```

*Hata yanıtı (`@apiError`) tanımlanmamış.*

**Örnek istek – Example 1 (Get booking):**

```bash
curl -i https://restful-booker.herokuapp.com/booking/1
```

---

<a id="createbooking"></a>
## CreateBooking  (`POST /booking`)

- apiDoc adı: `CreateBooking` · grup: `Booking`
- Açıklama: Creates a new booking in the API

### Header – Header

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `Content-Type` | string | Hayır | `application/json` | Sets the format of payload you are sending. Can be application/json or text/xml |
| `Accept` | string | Hayır | `application/json` | Sets what format the response body is returned in. Can be application/json or application/xml |

### Parametreler – Request body

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `firstname` | String | Hayır |  | Firstname for the guest who made the booking |
| `lastname` | String | Hayır |  | Lastname for the guest who made the booking |
| `totalprice` | Number | Hayır |  | The total price for the booking |
| `depositpaid` | Boolean | Hayır |  | Whether the deposit has been paid or not |
| `bookingdates.checkin` | Date | Hayır |  | Date the guest is checking in |
| `bookingdates.checkout` | Date | Hayır |  | Date the guest is checking out |
| `additionalneeds` | String | Hayır |  | Any other needs the guest has |

### Başarılı yanıt – Success 200

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `bookingid` | Number | Hayır |  | ID for newly created booking |
| `booking` | Object | Hayır |  | Object that contains |
| `booking.firstname` | String | Hayır |  | Firstname for the guest who made the booking |
| `booking.lastname` | String | Hayır |  | Lastname for the guest who made the booking |
| `booking.totalprice` | Number | Hayır |  | The total price for the booking |
| `booking.depositpaid` | Boolean | Hayır |  | Whether the deposit has been paid or not |
| `booking.bookingdates` | Object | Hayır |  | Sub-object that contains the checkin and checkout dates |
| `booking.bookingdates.checkin` | Date | Hayır |  | Date the guest is checking in |
| `booking.bookingdates.checkout` | Date | Hayır |  | Date the guest is checking out |
| `booking.additionalneeds` | String | Hayır |  | Any other needs the guest has |

**Başarılı yanıt örneği – JSON Response:**

```json
HTTP/1.1 200 OK

{
    "bookingid": 1,
    "booking": {
        "firstname": "Jim",
        "lastname": "Brown",
        "totalprice": 111,
        "depositpaid": true,
        "bookingdates": {
            "checkin": "2018-01-01",
            "checkout": "2019-01-01"
        },
        "additionalneeds": "Breakfast"
    }
}
```

**Başarılı yanıt örneği – XML Response:**

```xml
HTTP/1.1 200 OK

<?xml version='1.0'?>
<created-booking>
    <bookingid>1</bookingid>
    <booking>
        <firstname>Jim</firstname>
        <lastname>Brown</lastname>
        <totalprice>111</totalprice>
        <depositpaid>true</depositpaid>
        <bookingdates>
            <checkin>2018-01-01</checkin>
            <checkout>2019-01-01</checkout>
        </bookingdates>
        <additionalneeds>Breakfast</additionalneeds>
    </booking>
</created-booking>
```

**Başarılı yanıt örneği – URL Response:**

```url
HTTP/1.1 200 OK

bookingid=1&booking%5Bfirstname%5D=Jim&booking%5Blastname%5D=Brown&booking%5Btotalprice%5D=111&booking%5Bdepositpaid%5D=true&booking%5Bbookingdates%5D%5Bcheckin%5D=2018-01-01&booking%5Bbookingdates%5D%5Bcheckout%5D=2019-01-01
```

*Hata yanıtı (`@apiError`) tanımlanmamış.*

**Örnek istek – JSON example usage:**

```bash
curl -X POST \
  https://restful-booker.herokuapp.com/booking \
  -H 'Content-Type: application/json' \
  -d '{
    "firstname" : "Jim",
    "lastname" : "Brown",
    "totalprice" : 111,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}'
```

**Örnek istek – XML example usage:**

```bash
curl -X POST \
  https://restful-booker.herokuapp.com/booking \
  -H 'Content-Type: text/xml' \
  -d '<booking>
    <firstname>Jim</firstname>
    <lastname>Brown</lastname>
    <totalprice>111</totalprice>
    <depositpaid>true</depositpaid>
    <bookingdates>
      <checkin>2018-01-01</checkin>
      <checkout>2019-01-01</checkout>
    </bookingdates>
    <additionalneeds>Breakfast</additionalneeds>
  </booking>'
```

**Örnek istek – URLencoded example usage:**

```bash
curl -X POST \
  https://restful-booker.herokuapp.com/booking \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'firstname=Jim&lastname=Brown&totalprice=111&depositpaid=true&bookingdates%5Bcheckin%5D=2018-01-01&bookingdates%5Bcheckout%5D=2018-01-02'
```

---

<a id="updatebooking"></a>
## UpdateBooking  (`PUT /booking/:id`)

- apiDoc adı: `UpdateBooking` · grup: `Booking`
- Açıklama: Updates a current booking

### Header – Header

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `Content-Type` | string | Hayır | `application/json` | Sets the format of payload you are sending. Can be application/json or text/xml |
| `Accept` | string | Hayır | `application/json` | Sets what format the response body is returned in. Can be application/json or application/xml |
| `Cookie` | string | Evet | `token=<token_value>` | Sets an authorization token to access the PUT endpoint, can be used as an alternative to the Authorization |
| `Authorization` | string | Evet | `Basic` | YWRtaW46cGFzc3dvcmQxMjM=]   Basic authorization header to access the PUT endpoint, can be used as an alternative to the Cookie header |

### Parametreler – Url Parameter

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `id` | Number | Hayır |  | ID for the booking you want to update |

### Parametreler – Request body

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `firstname` | String | Hayır |  | Firstname for the guest who made the booking |
| `lastname` | String | Hayır |  | Lastname for the guest who made the booking |
| `totalprice` | Number | Hayır |  | The total price for the booking |
| `depositpaid` | Boolean | Hayır |  | Whether the deposit has been paid or not |
| `bookingdates.checkin` | Date | Hayır |  | Date the guest is checking in |
| `bookingdates.checkout` | Date | Hayır |  | Date the guest is checking out |
| `additionalneeds` | String | Hayır |  | Any other needs the guest has |

### Başarılı yanıt – Success 200

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `firstname` | String | Hayır |  | Firstname for the guest who made the booking |
| `lastname` | String | Hayır |  | Lastname for the guest who made the booking |
| `totalprice` | Number | Hayır |  | The total price for the booking |
| `depositpaid` | Boolean | Hayır |  | Whether the deposit has been paid or not |
| `bookingdates` | Object | Hayır |  | Sub-object that contains the checkin and checkout dates |
| `bookingdates.checkin` | Date | Hayır |  | Date the guest is checking in |
| `bookingdates.checkout` | Date | Hayır |  | Date the guest is checking out |
| `additionalneeds` | String | Hayır |  | Any other needs the guest has |

**Başarılı yanıt örneği – JSON Response:**

```json
HTTP/1.1 200 OK

{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 111,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

**Başarılı yanıt örneği – XML Response:**

```xml
HTTP/1.1 200 OK

<booking>
    <firstname>James</firstname>
    <lastname>Brown</lastname>
    <totalprice>111</totalprice>
    <depositpaid>true</depositpaid>
    <bookingdates>
      <checkin>2018-01-01</checkin>
      <checkout>2019-01-01</checkout>
    </bookingdates>
    <additionalneeds>Breakfast</additionalneeds>
</booking>
```

**Başarılı yanıt örneği – URL Response:**

```url
HTTP/1.1 200 OK

firstname=Jim&lastname=Brown&totalprice=111&depositpaid=true&bookingdates%5Bcheckin%5D=2018-01-01&bookingdates%5Bcheckout%5D=2019-01-01
```

*Hata yanıtı (`@apiError`) tanımlanmamış.*

**Örnek istek – JSON example usage:**

```bash
curl -X PUT \
  https://restful-booker.herokuapp.com/booking/1 \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Cookie: token=abc123' \
  -d '{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 111,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}'
```

**Örnek istek – XML example usage:**

```bash
curl -X PUT \
  https://restful-booker.herokuapp.com/booking/1 \
  -H 'Content-Type: text/xml' \
  -H 'Accept: application/xml' \
  -H 'Authorization: Basic YWRtaW46cGFzc3dvcmQxMjM=' \
  -d '<booking>
    <firstname>James</firstname>
    <lastname>Brown</lastname>
    <totalprice>111</totalprice>
    <depositpaid>true</depositpaid>
    <bookingdates>
      <checkin>2018-01-01</checkin>
      <checkout>2019-01-01</checkout>
    </bookingdates>
    <additionalneeds>Breakfast</additionalneeds>
  </booking>'
```

**Örnek istek – URLencoded example usage:**

```bash
curl -X PUT \
  https://restful-booker.herokuapp.com/booking/1 \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -H 'Accept: application/x-www-form-urlencoded' \
  -H 'Authorization: Basic YWRtaW46cGFzc3dvcmQxMjM=' \
  -d 'firstname=Jim&lastname=Brown&totalprice=111&depositpaid=true&bookingdates%5Bcheckin%5D=2018-01-01&bookingdates%5Bcheckout%5D=2018-01-02'
```

---

<a id="partialupdatebooking"></a>
## PartialUpdateBooking  (`PATCH /booking/:id`)

- apiDoc adı: `PartialUpdateBooking` · grup: `Booking`
- Açıklama: Updates a current booking with a partial payload

### Header – Header

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `Content-Type` | string | Hayır | `application/json` | Sets the format of payload you are sending. Can be application/json or text/xml |
| `Accept` | string | Hayır | `application/json` | Sets what format the response body is returned in. Can be application/json or application/xml |
| `Cookie` | string | Evet | `token=<token_value>` | Sets an authorization token to access the PUT endpoint, can be used as an alternative to the Authorization |
| `Authorization` | string | Evet | `Basic` | YWRtaW46cGFzc3dvcmQxMjM=]   Basic authorization header to access the PUT endpoint, can be used as an alternative to the Cookie header |

### Parametreler – Url Parameter

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `id` | Number | Hayır |  | ID for the booking you want to update |

### Parametreler – Request body

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `firstname` | String | Evet |  | Firstname for the guest who made the booking |
| `lastname` | String | Evet |  | Lastname for the guest who made the booking |
| `totalprice` | Number | Evet |  | The total price for the booking |
| `depositpaid` | Boolean | Evet |  | Whether the deposit has been paid or not |
| `bookingdates.checkin` | Date | Evet |  | Date the guest is checking in |
| `bookingdates.checkout` | Date | Evet |  | Date the guest is checking out |
| `additionalneeds` | String | Evet |  | Any other needs the guest has |

### Başarılı yanıt – Success 200

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `firstname` | String | Hayır |  | Firstname for the guest who made the booking |
| `lastname` | String | Hayır |  | Lastname for the guest who made the booking |
| `totalprice` | Number | Hayır |  | The total price for the booking |
| `depositpaid` | Boolean | Hayır |  | Whether the deposit has been paid or not |
| `bookingdates` | Object | Hayır |  | Sub-object that contains the checkin and checkout dates |
| `bookingdates.checkin` | Date | Hayır |  | Date the guest is checking in |
| `bookingdates.checkout` | Date | Hayır |  | Date the guest is checking out |
| `additionalneeds` | String | Hayır |  | Any other needs the guest has |

**Başarılı yanıt örneği – JSON Response:**

```json
HTTP/1.1 200 OK

{
    "firstname" : "James",
    "lastname" : "Brown",
    "totalprice" : 111,
    "depositpaid" : true,
    "bookingdates" : {
        "checkin" : "2018-01-01",
        "checkout" : "2019-01-01"
    },
    "additionalneeds" : "Breakfast"
}
```

**Başarılı yanıt örneği – XML Response:**

```xml
HTTP/1.1 200 OK

<booking>
    <firstname>James</firstname>
    <lastname>Brown</lastname>
    <totalprice>111</totalprice>
    <depositpaid>true</depositpaid>
    <bookingdates>
      <checkin>2018-01-01</checkin>
      <checkout>2019-01-01</checkout>
    </bookingdates>
    <additionalneeds>Breakfast</additionalneeds>
</booking>
```

**Başarılı yanıt örneği – URL Response:**

```url
HTTP/1.1 200 OK

firstname=Jim&lastname=Brown&totalprice=111&depositpaid=true&bookingdates%5Bcheckin%5D=2018-01-01&bookingdates%5Bcheckout%5D=2019-01-01
```

*Hata yanıtı (`@apiError`) tanımlanmamış.*

**Örnek istek – JSON example usage:**

```bash
curl -X PUT \
  https://restful-booker.herokuapp.com/booking/1 \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Cookie: token=abc123' \
  -d '{
    "firstname" : "James",
    "lastname" : "Brown"
}'
```

**Örnek istek – XML example usage:**

```bash
curl -X PUT \
  https://restful-booker.herokuapp.com/booking/1 \
  -H 'Content-Type: text/xml' \
  -H 'Accept: application/xml' \
  -H 'Authorization: Basic YWRtaW46cGFzc3dvcmQxMjM=' \
  -d '<booking>
    <firstname>James</firstname>
    <lastname>Brown</lastname>
  </booking>'
```

**Örnek istek – URLencoded example usage:**

```bash
curl -X PUT \
  https://restful-booker.herokuapp.com/booking/1 \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -H 'Accept: application/x-www-form-urlencoded' \
  -H 'Authorization: Basic YWRtaW46cGFzc3dvcmQxMjM=' \
  -d 'firstname=Jim&lastname=Brown'
```

---

<a id="deletebooking"></a>
## DeleteBooking  (`DELETE /booking/1`)

- apiDoc adı: `DeleteBooking` · grup: `Booking`
- Açıklama: Deletes a booking from the API. Requires an authorization token to be set in the header or a Basic auth header.

### Header – Header

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `Cookie` | string | Evet | `token=<token_value>` | Sets an authorization token to access the DELETE endpoint, can be used as an alternative to the Authorization |
| `Authorization` | string | Evet | `Basic` | YWRtaW46cGFzc3dvcmQxMjM=]   Basic authorization header to access the DELETE endpoint, can be used as an alternative to the Cookie header |

### Parametreler – Url Parameter

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `id` | Number | Hayır |  | ID for the booking you want to update |

### Başarılı yanıt – Success 200

| Alan | Tip | Opsiyonel | Varsayılan | Açıklama |
|---|---|---|---|---|
| `OK` | String | Hayır |  | Default HTTP 201 response |

**Başarılı yanıt örneği – Response:**

```json
HTTP/1.1 201 Created
```

*Hata yanıtı (`@apiError`) tanımlanmamış.*

**Örnek istek – Example 1 (Cookie):**

```bash
curl -X DELETE \
  https://restful-booker.herokuapp.com/booking/1 \
  -H 'Content-Type: application/json' \
  -H 'Cookie: token=abc123'
```

**Örnek istek – Example 2 (Basic auth):**

```bash
curl -X DELETE \
  https://restful-booker.herokuapp.com/booking/1 \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Basic YWRtaW46cGFzc3dvcmQxMjM='
```
