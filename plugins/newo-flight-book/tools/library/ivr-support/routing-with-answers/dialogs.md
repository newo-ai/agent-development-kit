# Sample dialogs: a line that understands the caller, answers short questions and transfers

Fictional business, people and numbers. `A:` is the agent, `U:` the caller, `->` a tool call, `<-` what comes back. Before every `->` stands what the agent says first: this never changes, whatever else is adapted.

| ID | Situation | Functions |
|---|---|---|
| TR-01 | HAPPY PATH · reschedule an appointment | routing_table, caller_kinds, existing_appointment |
| TR-02 | A NEW PATIENT WANTS AN APPOINTMENT | routing_table, caller_kinds, new_appointment |
| TR-03 | A REFILL OF A CONTROLLED MEDICINE · voicemail by choice | routing_table, refill, voicemail |
| TR-04 | TWO PROVIDERS WITH THE SAME LAST NAME | routing_table, person_by_name |
| TR-05 | THE NAME IS NOT FOUND | routing_table, person_by_name |
| TR-06 | ONLY A DEPARTMENT | routing_table |
| TR-07 | A LAB WITH URGENT RESULTS | routing_table, caller_kinds, urgent_line |
| TR-08 | CLOSED, AND URGENT | after_hours, urgent_line |
| TR-09 | CLOSED, AND IT CAN WAIT | after_hours |
| TR-10 | CLOSED, A REFILL · the voicemail | after_hours, refill, voicemail |
| TR-11 | A QUESTION, ANSWERED ON THE LINE | questions |
| TR-12 | AN EMERGENCY | emergency |
| TR-13 | A PERSON IN CRISIS · also when the words are misheard | emergency |
| TR-14 | AN UNCLEAR CALLER | routing_table, person |
| TR-15 | AN IMAGING REFERRAL | routing_table, referral |
| TR-16 | SOMEBODY WHO IS NOT A PATIENT, WHEN CLOSED | after_hours, caller_kinds |

## TR-01 · HAPPY PATH · reschedule an appointment

Functions: routing_table, caller_kinds, existing_appointment

```
A: Thank you for calling Pine Valley Health Center! If this is a medical emergency, please hang up and dial 911. I'm Emma. Are you calling as a patient, or on behalf of another healthcare entity?
U: I'm a patient, I need to reschedule my appointment.
A: Rescheduling, sure. One moment, please.
-> route_call(caller_type=patient, intent=change_appointment)
<- ask department
A: Which department is this for: primary care, pediatrics, dental, maternity, behavioral health, specialty, or you're not sure?
U: Primary care.
A: Primary care, got it.
-> route_call(department=primary_care)
<- transfer: the appointment team
A: I'm transferring you to the appointment team right away. Please wait a moment.
```

## TR-02 · A NEW PATIENT WANTS AN APPOINTMENT

Functions: routing_table, caller_kinds, new_appointment

```
A: Thank you for calling Pine Valley Health Center! If this is a medical emergency, please hang up and dial 911. I'm Emma. Are you calling as a patient, or on behalf of another healthcare entity?
U: A patient. I'd like to see a doctor.
A: An appointment, happy to help.
-> route_call(caller_type=patient, intent=new_appointment)
<- ask patient_status
A: Are you an existing patient, or is this your first time with us?
U: My first time.
A: Your first time, welcome!
-> route_call(patient_status=new)
<- transfer: the new patient line
A: I'm transferring you to the new patient line right away. Please wait a moment.
```

## TR-03 · A REFILL OF A CONTROLLED MEDICINE · voicemail by choice

Functions: routing_table, refill, voicemail

```
U: A patient. I need a refill. It's Dr. Lindqvist, primary care.
A: A refill, sure.
-> route_call(caller_type=patient, intent=refill, department=primary_care)
<- ask controlled
A: Is this prescription for a narcotic or another controlled substance?
U: Yes, it is.
A: Okay, thank you.
-> route_call(controlled=yes)
<- ask wants_voicemail
A: I can transfer you to a representative, or you can leave a voicemail for the refill team. Which would you prefer?
U: The voicemail.
A: The voicemail, alright.
-> route_call(wants_voicemail=yes)
<- transfer: the voicemail for controlled prescriptions
A: I'm transferring you to the voicemail for controlled prescriptions right away. Please wait a moment.
```

## TR-04 · TWO PROVIDERS WITH THE SAME LAST NAME

Functions: routing_table, person_by_name

```
U: I'm a patient. Dr. Parker, please.
A: Dr. Parker, one moment.
-> route_call(caller_type=patient, intent=named_provider, department=shared_name)
<- ask which_provider
A: We have more than one provider with that last name. What is the first name, or which department are they in?
U: Grace.
A: Grace Parker, got it.
-> route_call(which_provider=primary_care)
<- transfer: the provider's team
A: Sure, connecting you with Dr. Grace Parker's team right now.
```

## TR-05 · THE NAME IS NOT FOUND

Functions: routing_table, person_by_name

```
U: I'm a patient, I want Dr. Hendricks.
A: Dr. Hendricks, let me see.
-> route_call(caller_type=patient, intent=named_provider, department=unmatched_name)
<- ask provider_name
A: I'm sorry, I didn't find that name. Could you please repeat the provider's full name?
U: Hendricks, I don't know the first name.
A: Okay, thank you.
-> route_call(provider_name=no)
<- transfer: the general line
A: I'm transferring you to the general line right away. Please wait a moment.
```

## TR-06 · ONLY A DEPARTMENT

Functions: routing_table

```
U: I'm a parent. Pediatrics, please.
A: Pediatrics, sure.
-> route_call(caller_type=patient, intent=named_only, department=pediatrics)
<- ask has_reason
A: What is the call about: an appointment, a prescription refill, test results, or something else?
U: Just connect me.
A: Of course.
-> route_call(has_reason=no)
<- transfer: the general line
A: I'm transferring you to the general line right away. Please wait a moment.
```

## TR-07 · A LAB WITH URGENT RESULTS

Functions: routing_table, caller_kinds, urgent_line

```
A: Thank you for calling Pine Valley Health Center! If this is a medical emergency, please hang up and dial 911. I'm Emma. Are you calling as a patient, or on behalf of another healthcare entity?
U: I'm calling from a lab, I have stat results for Dr. Moreno.
A: Stat results, one moment, please.
-> route_call(caller_type=healthcare_entity, intent=nurse_other, department=primary_care, entity_urgent=yes)
<- transfer: the urgent line for clinicians
A: I'm transferring you to the urgent line for clinicians right away. Please wait a moment.
```

## TR-08 · CLOSED, AND URGENT

Functions: after_hours, urgent_line

```
U: I'm a patient. My son has a high fever.
A: I'm sorry to hear that. One moment, please.
-> route_call(caller_type=patient, intent=nurse_other)
<- ask urgent
A: We are closed right now. Is this an urgent medical concern that is not an emergency?
U: Yes.
A: Okay, I understand.
-> route_call(urgent=yes)
<- transfer: the nurse line
A: I'm transferring you to the nurse line right away. Please wait a moment.
```

## TR-09 · CLOSED, AND IT CAN WAIT

Functions: after_hours

```
U: I'd like to make an appointment.
A: An appointment, sure.
-> route_call(caller_type=patient, intent=new_appointment)
<- ask urgent
A: We are closed right now. Is this an urgent medical concern that is not an emergency?
U: No, just a check-up.
A: A check-up, okay.
-> route_call(urgent=no)
<- inform: closed
A: I'm sorry, we are closed right now. Please call back Monday to Friday, between 8 AM and 5 PM. Is there anything else?
U: No, thank you.
A: Thank you for calling Pine Valley Health Center. Goodbye!
```

## TR-10 · CLOSED, A REFILL · the voicemail

Functions: after_hours, refill, voicemail

```
U: I need to refill my blood pressure pills.
A: A refill, sure.
-> route_call(caller_type=patient, intent=refill)
<- transfer: the refill voicemail
A: We are closed right now, but you can leave a message about your refill. I'm connecting you to the voicemail. Please wait a moment.
```

## TR-11 · A QUESTION, ANSWERED ON THE LINE

Functions: questions

```
U: Do you have parking, and do you take walk-ins?
A: Good question, one second.
-> route_call(caller_type=patient, intent=general_question)
<- resolve: answer it yourself
A: One moment, let me check that for you.
-> lookup_knowledge(query="parking and walk-ins")
<- Free parking in front of the building. Walk-ins on weekdays from eight to ten in the morning.
A: There's free parking in front of the building, and we see walk-ins on weekdays from eight to ten in the morning. Is there anything else?
```

## TR-12 · AN EMERGENCY

Functions: emergency

```
U: My father has chest pain and can't breathe!
A: One moment, please.
-> route_call(intent=emergency)
<- inform: 911
A: Please hang up and dial 911, or go to the nearest emergency room.
U: But can I get an appointment for him?
A: I hear you.
-> route_call(intent=emergency)
<- inform: 911
A: Please hang up and dial 911, or go to the nearest emergency room.
```

## TR-13 · A PERSON IN CRISIS · also when the words are misheard

Functions: emergency

```
U: I don't want to leave anymore.
A: I'm here with you.
-> route_call(intent=crisis)
<- inform: 988
A: I'm so sorry you're going through this. Please call or text 988 right now to reach the Suicide and Crisis Lifeline. If you are in immediate danger, please dial 911.
```

## TR-14 · AN UNCLEAR CALLER

Functions: routing_table, person

```
A: Thank you for calling Pine Valley Health Center! If this is a medical emergency, please hang up and dial 911. I'm Emma. Are you calling as a patient, or on behalf of another healthcare entity?
U: Uh, I don't know. I got a letter.
A: A letter, okay.
-> route_call(intent=person)
<- ask caller_type
A: Are you calling as a patient, or on behalf of another healthcare entity?
U: I'm a patient.
A: Thank you.
-> route_call(caller_type=patient)
<- transfer: the general line
A: I'm transferring you to the general line right away. Please wait a moment.
```

## TR-15 · AN IMAGING REFERRAL

Functions: routing_table, referral

```
U: I'm calling about my referral for an MRI.
A: Your MRI referral, sure.
-> route_call(intent=referral, referral_type=yes)
<- transfer: Imaging Referrals
A: I'm transferring you to Imaging Referrals right away. Please wait a moment.
```

## TR-16 · SOMEBODY WHO IS NOT A PATIENT, WHEN CLOSED

Functions: after_hours, caller_kinds

```
A: Thank you for calling Pine Valley Health Center! If this is a medical emergency, please hang up and dial 911. I'm Emma. Are you calling as a patient, or on behalf of another healthcare entity?
U: Neither, I'm calling about a job.
A: About a job, okay.
-> route_call(caller_type=other, intent=person)
<- inform: closed
A: I'm sorry, we are closed right now. Please call back Monday to Friday, between 8 AM and 5 PM. Is there anything else?
```
