# Essential Locators for MyPerfectResume.com Resume Creation Flow

## Overview
This document outlines the minimal, essential locators needed to trigger and navigate the resume creation process from www.myperfectresume.com to the contact info page.

## Flow Summary

```
Landing Page → How It Works → Experience Level → Choose Template → Contact Info
```

## 1. Landing Page (www.myperfectresume.com)

**Purpose:** Entry point to start resume building

**Essential Locators:**
- **Build Resume CTA (Primary):** `.btn.btn-primary[href='/build-resume']`
- **Build Resume CTA (XPath):** `//a[contains(@class,'btn-primary') and contains(text(),'Build my resume today')]`

**Action:** Click "Build my resume today" button to navigate to How It Works page

---

## 2. How It Works Page (/build-resume)

**Purpose:** Onboarding introduction page

**Essential Locators:**
- **Next Button (ID):** `#hiw-btn`
- **Next Button (XPath):** `//button[@id='hiw-btn' and @type='button']`
- **Next Button (Text):** `//button[text()='Next']`

**Action:** Click "Next" button to proceed to Experience Level page

---

## 3. Experience Level Page (/build-resume/experience-level)

**Purpose:** User selects their work experience level

**Essential Locators:**

### Experience Level Buttons:
- **No Experience:** `button[value='0 Years']`
- **Less than 3 years:** `button[value='0-3 Years']`
- **3-5 Years:** `button[value='3-5 Years']`
- **5-10 Years:** `button[value='5-10 Years']`
- **10+ Years:** `button[value='10+ Years']`

### Student Status (appears after selecting "No Experience" or "Less than 3 years"):
- **Yes (Student):** `button[value='student']`
- **No (Not Student):** `button[value='not student']`

**Action:** 
1. Click one of the experience level buttons
2. If student question appears, click Yes or No
3. Automatically proceeds to Choose Template page

---

## 4. Choose Template Page (/build-resume/choose-template)

**Purpose:** User selects a resume template

**Essential Locators:**
- **Use This Template:** `//button[contains(text(),'Use this template')]`
- **Next Button:** `//button[text()='Next']`
- **Filters Button:** `//button[text()='Filters']`

**Action:** 
1. Click "Use this template" on any template
2. Scroll down and click "Next" button
3. Proceeds to Contact Info page

---

## 5. Contact Info Page (/build-resume/contact-info)

**Purpose:** First form in resume builder - collect contact information

**Essential Locators:**

### Navigation Buttons:
- **Next Button:** `//button[contains(@class,'btn-primary') and text()='Next']`
- **Back Button:** `//button[contains(@class,'btn-back')]`
- **Personal Details Button:** `//button[contains(@class,'personal-details')]`

### Form Fields:
- **First Name:** `//input[@name='FNAM']`
- **Last Name:** `//input[@name='LNAM']`
- **Email:** `//input[@name='EMAI']`
- **Phone:** `//input[@name='HPHN']`
- **City:** `//input[@id='city']` or `//input[@name='CITY']`
- **State:** `//input[@id='state']` or `//input[@name='STAT']`
- **Zip Code:** `//input[@id='zip']` or `//input[@name='ZIPC']`

**Action:** Fill form fields and click Next to continue building resume

---

## Key Observations

### Simplified Landing Page
The landing page originally contained 1400+ lines of locators. The essential flow only requires:
- **ONE primary CTA button** to start building a resume
- No need for complex experiment flags, mobile variants, or legacy locators

### Linear Navigation
The flow follows a simple linear path:
1. Click "Build my resume today" on landing page
2. Click "Next" on How It Works
3. Select experience level
4. Select template and click Next
5. Arrive at Contact Info page

### No Authentication Required
The initial flow does not require login or authentication until later in the process.

---

## Files Updated

1. **landing_page-locators.json** - Streamlined to essential CTA button
2. **onboarding-locators.json** - Added How It Works and Experience Level locators
3. **choose_template-locators.json** - Simplified to template selection essentials
4. **contact_info-locators.json** - Kept essential form fields and navigation buttons

---

## Testing Recommendations

To test the complete flow:

```python
# 1. Navigate to landing page
driver.get("https://www.myperfectresume.com")

# 2. Click Build Resume CTA
driver.find_element(By.CSS_SELECTOR, ".btn.btn-primary[href='/build-resume']").click()

# 3. Click Next on How It Works
driver.find_element(By.ID, "hiw-btn").click()

# 4. Select Experience Level
driver.find_element(By.CSS_SELECTOR, "button[value='3-5 Years']").click()

# 5. Click Use This Template (first template)
driver.find_element(By.XPATH, "//button[contains(text(),'Use this template')]").click()

# 6. Scroll and Click Next
driver.find_element(By.XPATH, "//button[text()='Next']").click()

# 7. Verify arrival at Contact Info page
assert "contact" in driver.current_url.lower()
```

---

## Conclusion

The resume creation process from www.myperfectresume.com requires far fewer locators than previously documented. By focusing on the essential elements of each page, automation scripts can be:
- **More maintainable** - Fewer locators to update when UI changes
- **More reliable** - Focused on stable, primary interaction elements
- **Easier to understand** - Clear purpose for each locator

The updated JSON files in `mpr_locators/` now reflect this simplified approach.
