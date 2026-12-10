/*
* Author: Zorn
* Closes the map and waits until it is closed. Scheduled only.
*
* Arguments:
* None
*
* Return Value:
* Closed within 5 s? <BOOL>
*
* Example:
* call autotest_helper_fnc_closeMap
*/

openMap [false, false];
[{ !visibleMap }, 5] call autotest_fnc_waitFor
