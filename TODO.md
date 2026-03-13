# TODO: Implement Automatic Follow-up Appointment Creation

## Steps to Complete

- [x] Import Appointment model in records/views.py
- [x] Modify medical_record_create view to create follow-up appointment if follow_up_date is set
- [x] Modify medical_record_update view to create follow-up appointment if follow_up_date is set
- [x] Use the same time as the visit_date for the follow-up appointment
- [ ] Test the functionality by creating/updating a medical record with follow_up_date and verifying the appointment is created
